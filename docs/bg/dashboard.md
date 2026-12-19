# 07 · Табло и история с .NET 10

[Съдържание](README.md) · [English](../en/dashboard.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Стартирай таблото без платка

**Този проект добавя компютър към станцията от 06. Приложението на ASP.NET Core чете датчика през пет секунди, рисува последните 120 проби и записва CSV.**

![Стартирай таблото без платка](../../assets/dashboard-bg.png)

_Екранна снимка от включения симулатор. Използвай бутона в горния десен ъгъл за смяна на езика._

### Първо пускане

Инсталирай .NET 10 SDK. На Mac с Apple Silicon избери Arm64, на Intel Mac избери x64. В нов терминал от основната папка провери SDK и стартирай сървъра.

```text
dotnet --list-sdks
dotnet run --project host/Dashboard --no-launch-profile
```

Отвори http://127.0.0.1:5180 в браузър на същия компютър. Трябва да виждаш „Симулация“. След 15 секунди провери дали има няколко точки. Натисни „Изтегли CSV“ и виж заглавието utc,temp_c. Спри с Ctrl+C.

> [!IMPORTANT]
> Без STATION_URL таблото записва примерни данни в demo.csv. При зададен адрес записва в station.csv, дори когато връзката прекъсне. Файловете са в работната папка на приложението.

[.NET 10 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) · [Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis?view=aspnetcore-10.0)

## Свържи истинския датчик

![Свържи истинския датчик](../../assets/maps/dashboard-bg.svg)

### Конфигурация на компютъра

Остави Station от 06 на ESP32-S3. Провери /reading от същия компютър. Замени примерния IP и изпълни командата за твоята среда, после стартирай приложението.

```text
# macOS / Linux
export STATION_URL=http://192.168.1.42/reading
# Windows PowerShell
$env:STATION_URL="http://192.168.1.42/reading"
# Both
dotnet run --project host/Dashboard --no-launch-profile
```

### Провери пътя на една проба

1. Сравни tempC от устройството с графиката. Те могат да се различават леко. Датчикът мери през 2 s, а сървърът пита през 5 s. В браузъра отвори и http://127.0.0.1:5180/api/history.

2. Изключи USB на платката за 20 s. Очаквай „Няма данни“ и празни стойности в CSV. Включи я отново. Ако адресът се е сменил, обнови STATION_URL и рестартирай процеса.

> [!IMPORTANT]
> За да върнеш симулацията, изчисти променливата с unset STATION_URL в Bash или Remove-Item Env:STATION_URL в PowerShell. Стартирай отново.

## Как се пазят достоверни данни

### Два часовника и една опашка

Времето на датчика показва възрастта на измерването. Компютърът записва часа на получаване в UTC. Отговор без поле ageMs, със стойност над 6000 ms или с невалидна температура създава празна точка. В графиката прекъсването остава видимо.

Опашката пази последните 120 отговора в паметта. При период 5 s това са около десет минути. След рестарт графиката започва отначало. CSV остава на диска и към него се добавят новите записи.

### Повтори автоматичната проверка

Спри работещото табло, за да освободиш порт 5180. От основната папка изпълни следната команда с Python 3.10+ и .NET 10 SDK. В Windows можеш да замениш python3 с py -3.

```text
python3 tests/dashboard.py
```

| Отговор | Резултат от датчика | В историята |
| --- | --- | --- |
| 200 | 22.75 °C, 50 ms | 22.75 |
| 503 | Липсва проба | null |
| 200 | 20.5 °C, 7000 ms | null |
| 200 | −127 °C | null |
| 200 | 24.0 °C, 100 ms | 24.00 |

Тестът стартира локален имитатор и отделен процес на .NET. Той проверява /api/history, началната страница и CSV. Изчакай Dashboard integration OK. Временните измервания остават отделени от истинската история.

> [!IMPORTANT]
> При продължителна работа добави ротация на файловете. Тази учебна реализация зарежда целия CSV в паметта при сваляне. Таблото слуша само на 127.0.0.1.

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

[← Мрежов датчик с HTTP API](station.md)   ·   [→ Телеметрия с MQTT](mqtt.md)
