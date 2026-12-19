from decimal import Decimal
from urllib.parse import quote
from pathlib import Path
import re
def l10n(line,bg):
    fields=line.strip().split(' § ')
    assert len(fields) in [1,2], line
    return fields[0 if bg else -1].strip()
def rows(doc,bg):
    return [l10n(x,bg) for x in Path('book/'+doc).read_text().splitlines() if x.strip()]
def bio(bg):
    out=[]
    for f in ['start','uno','esp','host','lab']:
        for line in rows(f+'.txt',bg):
            if line.startswith('='):
                slug,title=line[1:].split('|',1)
                out.append((slug,title,[]))
            else:out[-1][2].append(line)
    return out
titles=[
('Подготовка на работното място','Setting up the bench'),
('Колко време е светло на рафта?','How long is the shelf in light?'),
('Колко е пълна кутията?','How full is the bin?'),
('Макет на бариера с брояч','A tabletop gate with a counter'),
('Температурен дневник по USB','A USB temperature logger'),
('Термометър с OLED екран','An OLED thermometer'),
('Мрежов датчик с HTTP API','A network sensor with an HTTP API'),
('Табло и история с .NET 10','A dashboard and history with .NET 10'),
('Телеметрия с MQTT','MQTT telemetry'),
('Проверки и справочници','Checks and references')]
slugs=['start','light','bin','gate','logger','panel','station','dashboard','mqtt','reference']
parts=[
('01','Cytron Maker UNO · 3408','9.51','maker-uno'),
('01','USB-A → Micro-B · 2811','1.69','micro-usb-cable-1m'),
('01','Breadboard 400 · 2474','3.00','breadboard-400'),
('01','40 × M-M · 20 cm','3.30','wires-kit-40-m-m'),
('01','LDR · PGM5526','0.97','https://vikiwat.com/photoresistor-pgm5526-100mw-150vdc-540nm'),
('01','4.7 kΩ · 1/4 W · 127504','0.13','https://vikiwat.com/rezistor-47-kohm-250mw-5-vagleroden'),
('02','HC-SR04 · 2154','3.00','hc-sr04'),
('02','40 × M-F · 20 cm','3.30','wires-kit-40-m-f'),
('03','FEETECH FS90','4.60','feetech-fs90'),
('03','AA × 4 · holder · ON/OFF','2.05','holder-aa-4'),
('03','4 × NiMH AA · 1.2 V','14.27','https://vikiwat.com/rechargeable-battery-1-2v-2100mah-aa.html'),
('04','DS18B20 · 1-Wire · 1 m','3.30','one-wire-temp'),
('04','4.7 kΩ · 1/4 W · 127504','0.13','https://vikiwat.com/rezistor-47-kohm-250mw-5-vagleroden'),
('05','Waveshare ESP32-S3 N16R8 · 3401','12.15','esp32-s3-dev-kit-n16r8'),
('05','USB-A → USB-C · 3125','2.64','usb-c-cable-1m'),
('05','SSD1306 · 128 × 32 · 3054','7.50','oled-091-blue')]
def url(x):
    return x if x.startswith('https') else 'https://erelement.com/shop/'+x+'/'
def total(groups):
    return sum(Decimal(r[2]) for r in parts if int(r[0]) in groups)
photos=[
('uno','Arduino Uno Rev3 with Atmega328P.jpg','HonCode','CC0 1.0','publicdomain/zero/1.0/'),
('esp2','ESP32-S3 on paper.jpg','VectorVoyager','CC BY-SA 4.0','licenses/by-sa/4.0/'),
('bread','Metal contacts within a breadboard.jpg','Zeroping','CC BY 4.0','licenses/by/4.0/'),
('ldr','LDResistor.jpg','Ulfbastel','Public domain',''),
('sonar','SparkFun HC-SR04 Ultrasonic-Sensor 13959-01a.jpg','SparkFun','CC BY 2.0','licenses/by/2.0/'),
('servo','Tower Pro SG90 micro servo motor.jpg','Suyash Dwivedi','CC BY-SA 4.0','licenses/by-sa/4.0/'),
('probe','Sonda de Temperatura Impermeável DS18B20.png','Luiz Augusto Souza de Mesquita','CC0 1.0','publicdomain/zero/1.0/')]
def photoLink(s):return 'https://commons.wikimedia.org/wiki/File:'+quote(s.replace(' ','_'))
refs={
'meter':('UNI-T UT33D+','https://vikiwat.com/multitset-ut33d-tsifrov-lcd-vdc-vac-adc-ohm-uni-t'),
'clamp':('WAGO 221-413','https://vikiwat.com/terminal-quick-splice-02-4-mm2-trible-wago-221-413'),
'charger':('AA NiMH · Vikiwat','https://vikiwat.com/zariadni-za-akumulatorni-baterii?showStoreAvailable=1'),
'ide':('Arduino IDE','https://www.arduino.cc/en/software/'),
'boot':('Arduino UNO R3','https://docs.arduino.cc/tutorials/uno-rev3/getting-started'),
'maker':('Cytron Maker UNO · p. 6','https://cdn.cytron.io/makeruno/Maker_UNO_Starter_Kit_Module.pdf#page=6'),
'bb':('Adafruit · Breadboard','https://learn.adafruit.com/lesson-0-getting-started/breadboard'),
'dmm':('Adafruit · Multimeters','https://learn.adafruit.com/multimeters/overview'),
'adc':('Arduino · Analog Input','https://docs.arduino.cc/tutorials/uno-rev3/AnalogInput'),
'time':('Arduino · millis()','https://docs.arduino.cc/language-reference/en/functions/time/millis/'),
'hc':('HC-SR04 · PDF','https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf'),
'sv':('Arduino · Servo','https://docs.arduino.cc/learn/electronics/servo-motors/'),
'fs':('FS90 · 4.8–6 V',url('feetech-fs90')),
'ds':('DS18B20 · PDF','https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf'),
'probe':('1-Wire · Erelement',url('one-wire-temp')),
'serial':('pySerial','https://pyserial.readthedocs.io/en/latest/tools.html'),
'esp':('ESP32 · Arduino IDE','https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html'),
'board':('ESP32-S3 · 3401',url('esp32-s3-dev-kit-n16r8')),
'pin':('DevKitC-1 · GPIO','https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html'),
'menu':('Espressif · Tools','https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html'),
'display':('Waveshare · 14657','https://www.waveshare.com/product/displays/oled/oled-3/0.91inch-oled-module.htm'),
'rt':('ESP-IDF · FreeRTOS','https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/freertos_idf.html'),
'net':('.NET 10 SDK','https://dotnet.microsoft.com/en-us/download/dotnet/10.0'),
'api':('Minimal APIs','https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis?view=aspnetcore-10.0'),
'broker':('Mosquitto','https://mosquitto.org/download/'),
'password':('mosquitto_passwd','https://mosquitto.org/man/mosquitto_passwd-1.html'),
'conf':('mosquitto.conf','https://mosquitto.org/man/mosquitto-conf-5.html'),
'sub':('mosquitto_sub','https://mosquitto.org/man/mosquitto_sub-1.html'),
'pub':('PubSubClient','https://pubsubclient.knolleary.net/api'),
'usb':('USB-C → USB-A',url('usb-c-otg-cable')),
'cc':('USB-C → USB-C',url('usb-c-usb-c-cable-1m')),
'cli':('Arduino CLI','https://arduino.github.io/arduino-cli/'),
'python':('Python 3','https://www.python.org/downloads/')}
def table(key,bg):
    tr=lambda a,b:a if bg else b
    split=lambda x:[l10n(row,bg).split('|') for row in x.strip().splitlines()]
    if key=='bom':
        a=[[tr('Проект','Project'),tr('Част или комплект','Part or pack'),tr('Магазин','Shop'),'EUR']]
        for n,t,p,l in parts:
            a.append([n,t,('Vikiwat' if 'vikiwat' in l else 'Erelement',url(l)),p])
        a.append(['',tr('Общо','Total'),'',str(total(range(1,6)))])
        return [0.14,.47,.23,.16],a
    if key=='budget':
        return [.47,.33,.2],split('''
Какво сглобяваш|Редове от списъка|EUR § Build|Shopping list groups|EUR
Светломер с таймер|01|18.60 § Light exposure counter|01|18.60
Четирите проекта с UNO|01 + 02 + 03 + 04|49.25 § All four UNO builds|01 + 02 + 03 + 04|49.25
Добавка за ESP32-S3 и OLED|05|22.29 § ESP32-S3 and OLED add-on|05|22.29
Целият курс без бариерата|01 + 02 + 04 + 05|50.62 § Entire course except the gate|01 + 02 + 04 + 05|50.62
Всички проекти|01–05|71.54 § All projects|01–05|71.54
''')
    if key=='libs':
        return [.5,.2,.3],split('''
Ядро или библиотека|Версия|Проект § Core or library|Version|Build
Arduino AVR Boards|1.8.6|01–04
esp32 · Espressif Systems|3.3.8|05, 06, 08
Servo · Arduino|1.2.2|03
OneWire · Paul Stoffregen|2.3.8|04, 05, 06, 08
DallasTemperature|3.9.0|04, 05, 06, 08
Adafruit BusIO|1.17.4|05
Adafruit GFX Library|1.12.6|05
Adafruit SSD1306|2.5.16|05
PubSubClient · Nick O’Leary|2.8.0|08
''')
    if key=='fields':return [.22,.78],split('''
Поле|Смисъл § Field|Meaning
ok|true при валидна скорошна проба § ok|true for a recent, valid reading
seq|Номер на опита за измерване от последния старт § seq|Measurement attempt number since boot
tempC|Температура на сондата в °C § tempC|Probe temperature in °C
ageMs|Изминали ms от края на измерването § ageMs|Elapsed ms since conversion completed
''')
    if key=='mock':return [.23,.47,.30],split('''
Отговор|Резултат от датчика|В историята § Response|Device result|In history
200|22.75 °C, 50 ms|22.75
503|Липсва проба|null § 503|No sample|null
200|20.5 °C, 7000 ms|null
200|−127 °C|null
200|24.0 °C, 100 ms|24.00
''')
    if key=='secret':return [.3,.7],split('''
Константа|Локална стойност § Constant|Local value
WIFI_NAME|Име на Wi-Fi мрежата на 2,4 GHz § WIFI_NAME|2.4 GHz network name
WIFI_KEY|Парола на тестовата Wi-Fi мрежа § WIFI_KEY|Lab Wi-Fi password
BROKER|Частен IPv4 адрес на брокера § BROKER|Private broker IPv4 address
USER_NAME|probe
USER_KEY|Парола за probe от mosquitto_passwd § USER_KEY|Password set for probe with mosquitto_passwd
''')
    if key=='protocol':return [.25,.17,.22,.16,.2],split('''
Етап|UTC|Средна °C|Макс. °C|Пропуски § Stage|UTC|Mean °C|Max °C|Missing
Покой|________|________|_______|_______ § Idle|________|________|_______|_______
Задача|________|________|_______|_______ § Workload|________|________|_______|_______
След края|________|________|_______|_______ § Cooldown|________|________|_______|_______
''')
    if key=='trouble':return [.30,.70],split('''
Симптом|Какво да направиш първо § Symptom|First action
Няма нов порт|Провери кабела за данни и USB гнездото. Изключи и включи само платката. § No new port|Check the data cable and USB socket. Reconnect only the board.
Upload failed|Затвори програмите за сериен достъп. Провери профила на платката и порта. § Upload failed|Close serial programs. Check the board profile and port.
Нечетлив текст|Избери 115200 baud и провери дали използваш UART на S3. § Garbled text|Use 115200 baud and check the S3 UART port.
ADC не се мени|Провери дали B7, D7 и A7 са в една и съща свързана група. § Fixed ADC|Check B7, D7 and A7 share the same connected strip.
INVALID|Провери D6/TRIG и D7/ECHO. Сложи плоска цел на 20 cm. § INVALID|Check D6/TRIG and D7/ECHO. Place a flat target 20 cm away.
Сервото трепти|Изключи пакета. Провери общия GND, заряда и свободното движение. § Servo jitters|Switch the pack off. Check ground, charge and freedom of movement.
FAULT|Изключи USB и провери DATA, поляритета и 4,7 kΩ между DATA и захранване. § FAULT|Unplug USB and check DATA, polarity and the 4.7 kΩ pull-up to the supply.
Devices: 0|Провери SDA на GPIO8, SCL на GPIO9, VCC и GND. § Devices: 0|Trace SDA on GPIO8, SCL on GPIO9, VCC and GND.
HTTP 503|Достигаш сървъра. Провери за нова валидна проба на сондата. § HTTP 503|The server was reached. Check the probe for a fresh valid sample.
Таблото е в демо|Провери STATION_URL в същия терминал, после рестартирай процеса. § Simulation shown|Check STATION_URL in the same shell and restart the process.
MQTT rc=5|Провери профила probe и паролата. За забранена тема провери и acl. § MQTT rc=5|Check the probe user and password. For denied topics check acl as well.
''')
    if key=='build':return [.4,.3,.3],split('''
Скеч|Флаш · байта|Статична RAM · B § Sketch|Flash · bytes|Static RAM · B
LightWatch|2 534|201
BinGauge|5 074|226
Gate|3 154|184
SerialProbe|5 764|248
BusScan|317 321|23 340
Panel|363 070|24 028
Station|931 339|46 264
Publisher|902 491|46 072
''')
    if key=='credits':
        return [.42,.36,.22],[[tr('Фотография','Photograph'),tr('Автор','Author'),tr('Лиценз','Licence')]]+[
        [(s,photoLink(s)),au,(li,'https://creativecommons.org/'+lk) if lk else li] for k,s,au,li,lk in photos]
    raise KeyError(key)
def readgroups(lines):
    block=[]
    for line in lines:
        if line.startswith('> '):
            block.append(line[2:]); continue
        if block:yield 'code',block;block=[]
        if line.startswith('@'):
            item,_,data=line[1:].partition(' ');yield item,data
        elif line.startswith('## '):yield 'sub',line[3:]
        elif line.startswith('! '):yield 'note',line[2:]
        elif re.match(r'^\d+\. ',line):yield 'step',line
        else:yield 'p',line
    if block:yield 'code',block
def expand(bg):
    pages=[]
    for idx,title,items in bio(bg):
        i=int(idx);blocks=[]
        pages.append([i,title,blocks])
        for kind,s in readgroups(items):
            if kind=='source':
                blocks.append(('file',s))
                lines=Path(s).read_text().splitlines()
                if len(lines)>52:
                    places=range(max(1,len(lines)//2-10),min(len(lines)-1,len(lines)//2+11))
                    cut=min(places,key=lambda j: 0.6*abs(len(lines)/2-j)+(0 if not lines[j-1].strip() else 5 if lines[j-1].startswith('}') else 8))
                    parts=[(0,lines[:cut]),(cut,lines[cut:])]
                else:parts=[(0,lines)]
                for n,(offset,chunk) in enumerate(parts):
                    assert len(chunk)<=54
                    title=Path(s).name + ('   ·   '+str(n+1)+' / 2' if len(parts)>1 else '')
                    pages.append([i,title,[('listing',(s,offset,chunk))]])
            else:blocks.append((kind,s))
    return pages
