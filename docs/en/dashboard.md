# 07 · A dashboard and history with .NET 10

[Contents](README.md) · [Български](../bg/dashboard.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## Run the dashboard without a board

**This project adds a computer to the station from 06. An ASP.NET Core application polls the sensor every five seconds, plots the latest 120 samples and writes a CSV file.**

![Run the dashboard without a board](../../assets/dashboard-en.png)

_Screenshot of the included simulator. Use the top-right button to switch languages._

### First run

Install the .NET 10 SDK. On an Apple Silicon Mac use Arm64. On an Intel Mac use x64. In a new terminal at the repository root check the SDK and start the server.

```text
dotnet --list-sdks
dotnet run --project host/Dashboard --no-launch-profile
```

Open http://127.0.0.1:5180 in a browser on the same computer. Look for “Simulation”. After 15 seconds check for several points. Click “Download CSV” and verify the utc,temp_c header. Stop with Ctrl+C.

> [!IMPORTANT]
> With no STATION_URL the app writes simulated values to demo.csv. With a configured URL it uses station.csv, even during an outage. Files live in the app working directory.

[.NET 10 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) · [Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis?view=aspnetcore-10.0)

## Connect the actual sensor

![Connect the actual sensor](../../assets/maps/dashboard-en.svg)

### Configure the computer

Keep Station from 06 on the ESP32-S3. Check /reading from this computer. Replace the example IP, use the appropriate command for your shell, then start the app.

```text
# macOS / Linux
export STATION_URL=http://192.168.1.42/reading
# Windows PowerShell
$env:STATION_URL="http://192.168.1.42/reading"
# Both
dotnet run --project host/Dashboard --no-launch-profile
```

### Follow a reading through the system

1. Compare tempC on the device with the chart. Readings may differ slightly. The device samples every 2 s and the server polls every 5 s. Also inspect http://127.0.0.1:5180/api/history in the browser.

2. Unplug the board for 20 s. Expect “No data” and blank values in the CSV. Reconnect it. If the address changed, update STATION_URL and restart the process.

> [!IMPORTANT]
> To restore simulation, use unset STATION_URL in Bash or Remove-Item Env:STATION_URL in PowerShell, then restart.

## Keeping the history trustworthy

### Two clocks and one queue

The device reports the age of a sample. The computer records its reception time in UTC. Missing ageMs, an age over 6000 ms or an invalid temperature produces a blank point. The gap remains visible on the chart.

The in-memory queue holds the last 120 responses. At a 5 s interval this covers about ten minutes. Restarting clears the chart. The CSV remains on disk and new rows append to it.

### Reproduce the integration check

Stop the running dashboard to release port 5180. From the repository root run this command with Python 3.10+ and the .NET 10 SDK. On Windows you can replace python3 with py -3.

```text
python3 tests/dashboard.py
```

| Response | Device result | In history |
| --- | --- | --- |
| 200 | 22.75 °C, 50 ms | 22.75 |
| 503 | No sample | null |
| 200 | 20.5 °C, 7000 ms | null |
| 200 | −127 °C | null |
| 200 | 24.0 °C, 100 ms | 24.00 |

The test starts a local sensor stub and a separate .NET process. It checks /api/history, the home page and CSV. Wait for Dashboard integration OK. Temporary readings stay separate from the real history.

> [!IMPORTANT]
> For long runs add log rotation. This training implementation loads the entire CSV into memory on download. The dashboard listens on 127.0.0.1 only.

[host/Dashboard/wwwroot/index.html](../../host/Dashboard/wwwroot/index.html)

[host/Dashboard/Program.cs](../../host/Dashboard/Program.cs)

```csharp
using System.Globalization;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();
var raw = Environment.GetEnvironmentVariable("STATION_URL");
bool demo = string.IsNullOrWhiteSpace(raw);
var uri = demo ? null : new Uri(raw!, UriKind.Absolute);
using var http = new HttpClient(new HttpClientHandler {
    AllowAutoRedirect = false
}) { Timeout = TimeSpan.FromSeconds(2) };
object gate = new();
Queue<Point> history = new();
var file = demo ? "demo.csv" : "station.csv";
app.UseDefaultFiles();
app.UseStaticFiles();
app.MapGet("/api/history", () => {
    lock (gate) return new { demo, points = history.ToArray() };
});
app.MapGet("/history.csv", () => {
    lock (gate) return File.Exists(file)
        ? Results.File(File.ReadAllBytes(file), "text/csv", file)
        : Results.NotFound();
});
var stop = app.Lifetime.ApplicationStopping;
async Task Poll() {
    using var timer = new PeriodicTimer(TimeSpan.FromSeconds(5));
    int n = 0;
    do {
        Reading? r = null;
        try {
            r = demo
                ? new(true, ++n, Math.Round(23 + 1.8 * Math.Sin(n / 4d), 2), 0)
                : await http.GetFromJsonAsync<Reading>(uri, stop);
        }
        catch (Exception ex) when (ex is HttpRequestException
            or TaskCanceledException or JsonException) {
            if (stop.IsCancellationRequested) return;
            Console.Error.WriteLine(ex.Message);
        }
        bool valid = r is { Ok: true, AgeMs: >= 0 and <= 6000,
                            TempC: >= -55 and <= 125, Seq: >= 0 };
        var p = new Point(DateTimeOffset.UtcNow, valid ? r!.TempC : null);
        var value = p.TempC?.ToString("F2", CultureInfo.InvariantCulture);
        lock (gate) {
            if (!File.Exists(file)) File.WriteAllText(file, "utc,temp_c\n");
            File.AppendAllText(file, $"{p.Utc:O},{value}\n", Encoding.UTF8);
            history.Enqueue(p);
            if (history.Count > 120) history.Dequeue();
        }
    } while (await timer.WaitForNextTickAsync(stop));
}
var polling = Poll();
var serving = app.RunAsync("http://127.0.0.1:5180");
if (await Task.WhenAny(polling, serving) == polling && polling.IsFaulted)
    await app.StopAsync();
try { await Task.WhenAll(polling, serving); }
catch (OperationCanceledException) when (stop.IsCancellationRequested) { }

record Reading(bool Ok, long? Seq, double? TempC, long? AgeMs);
record Point(DateTimeOffset Utc, double? TempC);
```

[← A network sensor with an HTTP API](station.md)   ·   [→ MQTT telemetry](mqtt.md)
