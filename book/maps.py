"""Vector connection maps. Same commands generate SVG and PDF artwork."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.colors import HexColor
INK='#153448'; BG='#EDF3F5'; GREEN='#02796E'; RED='#B83735'
BLUE='#2561B0'; AMBER='#9B5500'; PURPLE='#7441B5'; WHITE='#FFFFFF'
GRAY='#597282'; GOLD='#EDB64F'
def sketch(key,bg=False,pdf=None):
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="386" viewBox="0 0 900 386">']
    def tr(b,e):return b if bg else e
    def box(x,y,w,h,fill,r=10):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')
        if pdf:
            pdf.setFillColor(HexColor(fill));pdf.roundRect(x,386-y-h,w,h,r,fill=1,stroke=0)
    def dot(x,y,c,r=6):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
        if pdf:
            pdf.setFillColor(HexColor(c));pdf.circle(x,386-y,r,fill=1,stroke=0)
    def line(coords,c,w=5):
        pts=' '.join('%s,%s'%p for p in coords)
        out.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
        if pdf:
            pdf.setLineCap(1);pdf.setLineJoin(1);pdf.setStrokeColor(HexColor(c));pdf.setLineWidth(w)
            p=pdf.beginPath();p.moveTo(coords[0][0],386-coords[0][1])
            for x,y in coords[1:]:p.lineTo(x,386-y)
            pdf.drawPath(p)
    def tx(x,y,s,c=INK,size=21,anchor='middle',bold=True):
        s=str(s)
        out.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-weight="{700 if bold else 400}" text-anchor="{anchor}" font-size="{size}" fill="{c}">{escape(s)}</text>')
        if pdf:
            pdf.setFillColor(HexColor(c));pdf.setFont('bold' if bold else 'reg',size)
            {'middle':pdf.drawCentredString,'start':pdf.drawString,'end':pdf.drawRightString}[anchor](x,386-y,s)
    def jack(x,y,c):
        dot(x,y,WHITE,10);dot(x,y,c,7);dot(x,y,WHITE,2.4)
    def board(name,pins,x=24,width=192,side='l',title=50,fill=INK):
        box(x,title-30,width,pins[-1][1]-title+65,fill,15)
        tx(x+width/2,title+6,name,WHITE,21)
        line([(x+14,title+23),(x+width-14,title+23)],'#7196A5',1)
        for label,y,col in pins:
            xx=x+width if side=='l' else x
            tx(xx+(-20 if side=='l' else 20),y+7,label,WHITE,20,'end' if side=='l' else 'start')
            jack(xx,y,col)
    def wire(pts,c):
        line(pts,c);jack(*pts[0],c);jack(*pts[-1],c)
    def resistor(x,y1,y2):
        ym=(y1+y2)/2
        line([(x,y1),(x,y2)],GRAY,4)
        box(x-11,ym-32,22,64,'#EFCB94',5)
        for delta,col in [(-20,'#E8AD00'),(-8,'#743D98'),(3,'#BC3924'),(21,'#AC8437')]:
            box(x-11,ym+delta,22,5,col,0)
    def arrow(x,y,x2,c=GREEN):
        line([(x,y),(x2,y)],c,4);dx=10 if x2>x else -10
        line([(x2-dx,y-8),(x2,y),(x2-dx,y+8)],c,4)
    def label(x,y,t,col=INK):
        tx(x,y,t,col,19)
    def foot(t):
        tx(450,365,t,INK,18)
    box(0,0,900,386,BG,16)
    if key in ['light','probe','esp']:
        light=key=='light'; esp=key=='esp'
        v='3V3' if esp else '5V'; sig='A0' if light else 'GPIO4' if esp else 'D4'
        pins=[(v,100,RED),(sig,196,BLUE),('GND',292,INK)]
        board('ESP32-S3' if esp else 'Maker UNO',pins)
        box(324,24,366,310,'#CDDCE0',16); box(328,28,358,302,WHITE,13)
        for i,col in enumerate('ABCDE'):tx(390+i*63,59,col,GRAY,18)
        for num,y,c in [(5,100,RED),(6,148,GRAY),(7,196,BLUE),(8,244,GRAY),(9,292,INK)]:
            if num%2:box(362,y-13,304,26,{5:'#FBE2DC',7:'#DBEDFF',9:'#DFE8ED'}[num],7)
            tx(345,y-9 if num%2 else y+6,num,c,17)
            for x in range(390,643,63):dot(x,y,GRAY,6)
            if num%2:wire([(216,y),(390,y)],c)
        if light:
            line([(453,100),(453,196)],GRAY,4)
            dot(453,148,'#F9DDA9',30)
            line([(434,137),(469,137),(436,148),(469,148),(436,160),(471,160)],'#844226',4)
            tx(527,136,'LDR',AMBER,19)
            resistor(579,196,292);tx(623,231,'4k7',AMBER,17)
            for x,y in [(453,100),(453,196),(579,196),(579,292)]:dot(x,y,AMBER,7)
            for y,t,c in [(104,'A5 + B5',RED),(201,'A7 + B7 + D7',BLUE),(298,'A9 + D9',INK)]:tx(789,y,t,c,18)
        else:
            resistor(516,100,196);tx(554,134,'4k7',AMBER,18)
            for y in (100,196):dot(516,y,AMBER,7)
            board('DS18B20',[('VDD',100,RED),('DQ',196,BLUE),('GND',292,INK)],740,142,'r',50,GREEN)
            for y,c in [(100,RED),(196,BLUE),(292,INK)]:wire([(642,y),(740,y)],c)
        foot(tr('Всеки оцветен ред е отделна връзка.','Each shaded row is a separate electrical connection.'))
    elif key=='bin':
        rows=[('5V','VCC',102,RED),('D6','TRIG',164,GREEN),('D7','ECHO',226,BLUE),('GND','GND',288,INK)]
        board('Maker UNO',[(l,y,c) for l,r,y,c in rows])
        board('HC-SR04',[(r,y,c) for l,r,y,c in rows],557,317,'r',50,'#175678')
        for l,r,y,c in rows:wire([(216,y),(557,y)],c)
        tx(390,151,'10 µs',GREEN,18);tx(390,215,'5 V',BLUE,18)
        for y in [142,253]:
            dot(775,y,'#C6DAE1',50);dot(775,y,'#7E99AA',44);dot(775,y,'#1A3147',39)
            for i in [-2,-1,0,1,2]:
                line([(754, y+10*i),(796,y+10*i)],GRAY,2)
        foot(tr('Само за UNO. ECHO е 5 V.','UNO only. ECHO is a 5 V output.'))
    elif key=='gate':
        board('Maker UNO',[('D9',101,AMBER),('GND',179,INK)])
        board('FS90',[('PWM',101,AMBER),('GND',179,INK),('V+',270,RED)],692,181,'r',50,GREEN)
        wire([(216,101),(692,101)],AMBER);wire([(216,179),(692,179)],INK)
        box(253,246,294,74,INK)
        tx(400,296,'4 × AA NiMH',WHITE,22)
        wire([(345,246),(345,179)],INK);dot(345,179,INK,8)
        tx(324,236,'−',INK,26)
        wire([(547,270),(692,270)],RED);tx(570,254,'+',RED,23)
        tx(451,88,'1300 / 1700 µs',AMBER,18)
        tx(477,165,tr('Обща маса','Common ground'),INK,18)
        foot(tr('Плюсът на батериите отива само към сервото.','Battery positive goes to the servo only.'))
    elif key=='panel':
        board('ESP32-S3',[('3V3',99,RED),('GPIO8',156,GREEN),('GPIO9',213,PURPLE),('GND',270,INK)])
        board('OLED   128 × 32',[('VCC',99,RED),('SDA',156,GREEN),('SCL',213,PURPLE),('GND',270,INK)],574,299,'r',50,'#165565')
        for y,c in [(99,RED),(156,GREEN),(213,PURPLE),(270,INK)]:wire([(216,y),(574,y)],c)
        box(657,117,199,112,'#071D31',7);tx(756,164,'24.6 C','#76EADB',32);tx(756,206,'OK','#76EADB',27)
        tx(393,144,'DATA',GREEN,16);tx(393,199,'CLOCK',PURPLE,16)
        foot(tr('Сондата остава на GPIO4 със същия резистор.','Keep the probe on GPIO4 with its pull-up.'))
    elif key in ('station','mqtt','dashboard'):
        groups={'station':[('DS18B20','GPIO4'),('FreeRTOS','2 s'),('Queue × 1','Sample'),('HTTP','/reading')],
        'dashboard':[('ESP32-S3',':80'),('HttpClient','5 s'),('ASP.NET','127.0.0.1'),('CSV + UI',':5180')],
        'mqtt':[('ESP32-S3','Publisher'),('Wi-Fi','2.4 GHz'),('Mosquitto','TCP 1883'),('Client','lab/rack1/#')]}[key]
        for i,(l,r) in enumerate(groups):
            x=22+222*i
            box(x,90,183,113,INK if i%2==0 else GREEN,14)
            tx(x+91,137,l,WHITE,22);tx(x+91,175,r,'#D6F1F4',18)
            if i<3:arrow(x+186,146,x+216)
        a,b={'station':('200   {"ok":true,"tempC":23.50, ...}', '503   {"ok":false}'),
           'dashboard':('GET  /api/history','GET  /history.csv'),
           'mqtt':('lab/rack1/temp    →    JSON','lab/rack1/status    →    online / offline')}[key]
        tx(450,263,a,GREEN,23);tx(450,313,b,INK,22)
        tx(450,52,tr('Посока на данните','Data flow'),GRAY,19)
    elif key=='timing':
        for y,s in [(102,'TRIG'),(238,'ECHO')]:tx(34,y,s,INK,22,'start')
        line([(155,129),(249,129),(249,68),(302,68),(302,129),(841,129)],GREEN,5)
        line([(155,270),(369,270),(369,205),(735,205),(735,270),(841,270)],BLUE,5)
        for x,y in [(249,129),(302,129),(369,270),(735,270)]:line([(x,y+4),(x,y+37)],GRAY,1)
        tx(275,50,'10 µs',GREEN,20);tx(553,187,'1160 µs',BLUE,21)
        tx(553,311,'1160 / 58 = 20 cm',BLUE,21)
        foot(tr('Пример. Импулсите не са в мащаб.','Example. Pulse widths are not to scale.'))
    elif key=='hysteresis':
        for y,lab,c in [(94,'28 °C',RED),(212,'26 °C',GREEN)]:
            tx(94,y+6,lab,c,19);line([(154,y),(861,y)],c,2)
        line([(154,265),(296,94),(413,54),(512,141),(612,119),(714,212),(840,255)],BLUE,6)
        for x,y,col in [(296,94,RED),(714,212,GREEN)]:dot(x,y,col,9);line([(x,y+12),(x,290)],GRAY,1.5)
        for x,w,c,lab in [(154,142,GREEN,'OK'),(296,418,RED,'HOT'),(714,141,GREEN,'OK')]:
            box(x,292,w,46,c,0);tx(x+w/2,323,lab,WHITE,21)
        tx(612,54,tr('Температура във времето','Temperature over time'),INK,20)
    elif key=='debounce':
        for y,lab in [(102,tr('Бутон','Key')),(240,tr('Рамо','Arm'))]:tx(25,y,lab,INK,21,'start')
        line([(148,61),(222,61),(222,133),(238,133),(238,61),(252,61),(252,133),(268,133),(268,61),(288,61),(288,133),(526,133),(526,61),(850,61)],BLUE,4)
        line([(148,272),(385,272),(385,205),(749,205),(749,272),(850,272)],GREEN,5)
        for x in [288,385,749]:line([(x,141),(x,295)],GRAY,1.5)
        tx(336,174,'35 ms',INK,17);tx(570,254,'3000 ms',GREEN,22)
        tx(760,111,'HIGH',BLUE,17);tx(414,111,'LOW',BLUE,17)
        foot(tr('Продължителното натискане се брои веднъж.','One press counts once, even if held down.'))
    elif key=='uno':
        box(33,28,834,324,INK,23)
        box(19,141,111,85,'#C6D3DD',6);tx(74,191,'USB',INK,23)
        tx(454,181,'Maker UNO',WHITE,34)
        tx(454,218,'ATmega328P   /   5 V','#A6DFDE',21)
        for x,y,name in [(208,175,'D2'),(727,175,'D8')]:
            dot(x,y,'#486674',37);dot(x,y,'#D6E4E6',23)
            tx(x,y+7,name,INK,18)
        tx(208,238,tr('бутон','button'),WHITE,17)
        tx(727,238,tr('зумер','buzzer'),WHITE,17)
        for i,name in enumerate(['13','12','11','10','9','8','7','6','5','4','3','2','1','0']):
            x=176+i*48+(24 if i>5 else 0)
            use=name in ('2','4','6','7','8','9')
            jack(x,61,GREEN if use else GRAY);tx(x,101,name,GOLD if use else WHITE,19)
        for i,name in enumerate(['3V3','5V','GND','GND','VIN','A0','A1','A2','A3','A4','A5']):
            x=219+i*55+(39 if i>4 else 0)
            use=name in ('5V','GND','A0')
            jack(x,318,RED if name=='5V' else GREEN if use else GRAY)
            tx(x,293,name,GOLD if use else WHITE,17)
        tx(449,377,tr('Избрани изводи на UNO. USB е вляво.','Selected UNO pins. USB on the left.'),INK,18)
    elif key=='s3pins':
        tx(450,45,'ESP32-S3-DevKitC-1   /   J1',INK,27)
        for row,labels in enumerate([['3V3','3V3','RST','4','5','6','7','15','16','17','18'],['8','3','46','9','10','11','12','13','14','5V','G']]):
            y=84+row*125
            box(31,y,838,102,INK,12)
            for i,lab in enumerate(labels):
                x=72+i*75;pos=row*11+i+1
                tx(x,y+21,'#'+str(pos),'#C6D6E1',15)
                use=pos in (1,2,4,12,15,22)
                jack(x,y+47,GREEN if use else GRAY);tx(x,y+86,lab,GOLD if use else WHITE,23)
        foot(tr('Една редица, разделена на две. G означава GND.','One header shown in two halves. G means GND.'))
    else: raise ValueError(key)
    out.append('</svg>')
    if not pdf:Path('assets/maps/'+key+('-bg' if bg else '-en')+'.svg').write_text('\n'.join(out)+'\n')
