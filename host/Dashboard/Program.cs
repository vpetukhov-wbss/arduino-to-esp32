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
