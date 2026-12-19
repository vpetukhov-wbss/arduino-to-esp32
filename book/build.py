"""Run from the root with Python 3.10+, ReportLab 4.4 and Pygments."""
from data import *
from maps import sketch, INK, GREEN
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit, ImageReader
from pygments.lexers import CppLexer, PythonLexer, CSharpLexer
from pygments import lex
from pygments.token import Comment, Keyword, Name, Literal, Operator, String, Number
from collections import defaultdict
import os,sys,math
from functools import lru_cache

for name,f in [('reg','IBMPlexSans_400Regular.ttf'),('bold','IBMPlexSans_700Bold.ttf'),('hero','Manrope_700Bold.ttf'),('mono','DejaVuSansMono.ttf')]:
    p=Path('book/fonts')/f
    if not p.exists():p=next(Path('/usr/share/fonts/truetype').rglob(f))
    fm.registerFont(TTFont(name,str(p)))
W,H=A4; M=43; U=W-2*M
DEEP='#102C3B';GRAY='#446072';PAPER='#EFF4F5';ICE='#DCF5EE';GOLD='#FFBE49';DARK='#152D3A';White='#FFFFFF';TEAL='#006C63'
C=HexColor
def sw(t,font,size):return fm.stringWidth(t,font,size)
def wrap(t,font,size,w):
    out=[]
    for l in simpleSplit(t,font,size,w):
        while sw(l,font,size)>w+0.25:
            pos=len(l)-1
            while sw(l[:pos],font,size)>w-2:pos-=1
            out.append(l[:pos]);l=l[pos:]
        out.append(l)
    return out or ['']
@lru_cache(maxsize=32)
def imdim(file):return ImageReader(file).getSize()
def put(x,y,text,font='reg',s=11,col=INK,align=0):
    c.setFillColor(C(col));c.setFont(font,s)
    (c.drawString if not align else c.drawRightString if align==1 else c.drawCentredString)(x,H-y,text)
def rect(x,y,w,h,col=INK,r=0):
    c.setFillColor(C(col))
    if r:c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
    else:c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def img(f,x,y,w,h):
    iw,ih=imdim(f);factor=min(w/iw,h/ih)
    ww=iw*factor;hh=ih*factor
    c.drawImage(f,x+(w-ww)/2,H-y-hh-(h-hh)/2,ww,hh,mask='auto')
def urlbox(x,y,w,h,link):
    c.linkURL(link,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def a(x,y,w,h,ref):
    c.linkRect('',ref,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def cover():
    rect(0,0,W,H,'#FFFFFF')
    rect(0,0,W,13,TEAL)
    put(M,50,'WBSS    /    EMBEDDED SYSTEMS', 'bold',11,TEAL)
    put(W-M,50,lang.upper()+'    /    01', 'mono',10,GRAY,1)
    img('assets/photos/sonar.jpg',0,62,W,386)
    rect(0,459,W,H-459,DEEP)
    rect(M,492,54,4,GOLD)
    put(M,537,tr('ПРАКТИЧЕСКИ КУРС   /   8 ПРОЕКТА','PRACTICAL COURSE   /   8 PROJECTS'),'bold',13,'#9ADDD2')
    put(M,612,'Arduino', 'hero',67,White)
    put(M,685,'→ ESP32-S3','hero',62,White)
    put(M,738,tr('От първата схема до собствена станция с','From your first circuit to a monitoring station with'),'reg',18,'#D6E6EB')
    put(M,765,tr('Wi-Fi, MQTT и табло на .NET 10','Wi-Fi, MQTT and a .NET 10 dashboard'),'reg',18,'#D6E6EB')
    put(M,812,tr('БЪЛГАРСКО ИЗДАНИЕ','ENGLISH EDITION'),'bold',10,'#9ADDD2')
    put(W-M,812,'12 / 2026','mono',10,'#9ADDD2',1)
    c.bookmarkPage('cover');c.showPage()
def head(idx,n,title):
    rect(M,31,24,3,TEAL)
    put(M+32,36,'WBSS   /   ARDUINO → ESP32-S3','bold',9,TEAL)
    if idx>=0:put(W-M,36,('%02d'%idx)+'    /    '+['BENCH','ADC','ECHO','SERVO','1-WIRE','I²C','HTTP','ASP.NET','MQTT','LAB'][idx],'mono',9,GRAY,1)
    size=26.5
    while sw(title,'hero',size)>U:size-=.4
    put(M,83,title,'hero',size,DEEP)
    rect(M,H-46,U,.7,'#C9D8DB')
    put(M,H-26,tr('Съдържание','Contents')+'   /   '+lang.upper(),'bold',9,TEAL)
    if idx>=0:a(M,H-44,120,28,'toc')
    put(W-M,H-26,f'{n:02d}   /   {len(pages)+2}','mono',9.5,GRAY,1)
def contents():
    c.bookmarkPage('toc');c.addOutlineEntry(tr('Съдържание','Contents'),'toc')
    head(-1,2,tr('Съдържание','Contents'))
    put(M,122,tr('Избери глава. Връзката в долния ляв ъгъл те връща тук.','Choose a chapter. The bottom-left link returns you here.'),'reg',12,GRAY)
    desc=[('Покупки, безопасност, настройки и библиотеки','Shopping, safety, setup and libraries'),('Фоторезистор, АЦП и калибриране','Photoresistor, ADC and calibration'),('Ултразвук, проценти и звуков сигнал','Ultrasound, fill percentage and an audible warning'),('Серво, захранване и филтриране на бутон','Servo, power and switch debouncing'),('DS18B20, Python и CSV','DS18B20, Python and CSV'),('3,3 V, I²C скенер и хистерезис','3.3 V, I²C scanner and hysteresis'),('Wi-Fi, FreeRTOS и JSON','Wi-Fi, FreeRTOS and JSON'),('ASP.NET Core, симулатор и графика','ASP.NET Core, simulator and chart'),('Mosquitto, роли и възстановяване на връзка','Mosquitto, roles and reconnection'),('Диагностика, финална задача и източници','Troubleshooting, final challenge and sources')]
    for i,ti in enumerate(titles):
        y=150+i*58
        n=next(n for n,v in enumerate(pages,3) if v[0]==i)
        rect(M,y,U,.7,'#D8E3E5')
        put(M,y+28,'%02d'%i,'mono',11,TEAL);put(M+37,y+23,tr(*ti),'bold',14.2,DEEP)
        put(M+37,y+41,tr(*desc[i]),'reg',10.6,GRAY)
        put(W-M-5,y+29,str(n),'bold',14,TEAL,1);a(M,y,U,54,'p'+str(n))
    rect(M,741,U,34,ICE,6)
    put(M+11,763,tr('Бърз старт без хардуер    →    Табло в режим „Симулация“','Start without hardware    →    Dashboard in simulation mode'),'bold',11,TEAL)
    a(M,741,U,34,'p'+str(next(n for n,x in enumerate(pages,3) if x[0]==7)))
    c.showPage()
def listing(source,offset,lines):
    put(M,110,source,'mono',10.3,TEAL)
    rect(M,126,U,646,DEEP,10)
    if source.endswith('.py'):lexer=PythonLexer()
    elif source.endswith('.cs'):lexer=CSharpLexer()
    else:lexer=CppLexer()
    fs=min(10.3,(U-53)/(max(len(x) for x in lines)*sw('0','mono',1)))
    lineheight=min(fs*1.45,612/max(1,len(lines)-1))
    rect(M+33,140,.6,617,'#3B5666')
    for j,line in enumerate(lines):
        y=149+j*lineheight
        put(M+25,y,str(offset+j+1),'mono',8,'#94ADB7',1)
        x=M+42
        for tt,s in lex(line,lexer):
            s=s.replace('\n','')
            if not s:continue
            co=('#A4BDC7' if tt in Comment else '#FFCB79' if tt in Keyword else '#8DE7D2' if tt in String else '#FFC59B' if tt in Number else '#BFD6FF' if tt in Name.Function else '#F4FAF9')
            put(x,y,s,'mono',fs,co);x+=sw(s,'mono',fs)
    if len(lines)*lineheight<520:
        notes={'BusScan.ino':('Провери кода за потвърждение. При 0 от Wire.endTransmission() адресът е отговорил. Скенерът пропуска резервираните адреси и повтаря търсенето на всеки 3 s.','Check the acknowledgement. A Wire.endTransmission() result of 0 means the address replied. The scanner skips reserved addresses and repeats every 3 s.'),
        'LightWatch.ino':('Потърси реда, който добавя dt. Той използва предишното състояние, защото изтеклото време е преди новата проба.','Find the line that adds dt. It uses the previous state because the elapsed interval precedes the new sample.'),
        'SerialProbe.ino':('Когато pending е true, програмата пази началния момент и връща управлението до следващото извикване на loop().','While pending is true, the code keeps the starting time and yields until the next call to loop().'),
        'Publisher.ino':('Провери дали променливите за време са отделни за Wi-Fi, MQTT и измерването.','Check that Wi-Fi, MQTT and sampling each have independent timing variables.'),
        'Program.cs':('Името на файла зависи от режима. Тестовите и реалните измервания остават отделни.','The mode determines the output file. Simulated and actual measurements stay separate.')}
        if Path(source).name=='Program.cs' and offset:
            notes['Program.cs']=('Провери как се обработват неуспешните заявки и кога се премахва най-старата точка от опашката.','Trace failed requests and find the condition that removes the oldest point from the queue.')
        if Path(source).name in notes:
            rect(M+43,672,25,2,GOLD)
            for j,l in enumerate(wrap(tr(*notes[Path(source).name]),'reg',11,U-75)):put(M+43,697+j*15,l,'reg',11,'#B3DAE0')
def flow(blocks,ratio,draw=False):
    y=107.; font=11.7*ratio; leading=font*1.37; gap=10*ratio
    for kind,s in blocks:
        if kind in ['p','step','note','cap','lead','sub']:
            fs=font;fg=INK;face='reg';pad=0;yy=0;prefix=''
            if kind=='sub':
                fs=font*1.17;face='bold';fg=TEAL;y+=3*ratio
            if kind=='step':prefix,s=s.split('. ',1);pad=25
            if kind=='note':pad=14;yy=9*ratio;fs=font*.95
            if kind=='cap':fs=font*.86;fg=GRAY
            if kind=='lead':fs=font*1.13;fg=DEEP
            content=wrap(s,face,fs,U-pad-(pad if kind=='note' else 0))
            lh=fs*(1.34 if kind!='sub' else 1.2)
            ht=len(content)*lh+yy*2
            if draw:
                if kind=='note':
                    rect(M,y,U,ht,'#FFF2D6',6);rect(M,y+3,3,ht-6,'#DF9B1B')
                if prefix:
                    rect(M,y+.2,17,17,TEAL,4);put(M+8.5,y+12.0,prefix,'bold',10,White,2)
                for j,l in enumerate(content):put(M+pad,y+yy+fs+j*lh,l,face,fs,fg)
            y+=ht+gap*(.55 if kind=='sub' else 1)
        elif kind=='code':
            fs=min(10.1*ratio,(U-24)/max(1,max(sw(l,'mono',1) for l in s)))
            ht=13+len(s)*fs*1.42
            if draw:
                rect(M,y,U,ht,DEEP,6)
                for j,l in enumerate(s):put(M+11,y+6+fs+j*fs*1.42,l,'mono',fs,'#EAF8F7')
            y+=ht+gap
        elif kind=='map':
            w=U*min(1.0,ratio)*(.88 if s=='s3pins' else 1);h=w*386/900
            if draw:
                c.saveState();c.translate((W-w)/2,H-y-h);c.scale(w/900,w/900)
                sketch(s,bg,c);c.restoreState()
            y+=h+gap*.7
        elif kind=='screen':
            h=U*945/1440*min(ratio,1)
            if draw:img('assets/dashboard-'+lang+'.png',M,y,U,h)
            y+=h+gap
        elif kind=='pair':
            h=177*ratio
            if draw:
                for j,f in enumerate(s.split()):img('assets/photos/'+f+'.jpg',M+j*(U+10)/2,y,(U-10)/2,h)
            y+=h+gap*.7
        elif kind=='photo':
            fn,caption=s.split('|');fs=font*.94
            h=(142 if fn in ('bread','esp2') else 113)*ratio
            wi=h*1.45
            lines=wrap(caption,'reg',fs,U-wi-36)
            h=max(h,len(lines)*fs*1.35+15)
            if draw:
                rect(M,y,U,h,PAPER,7);img('assets/photos/'+fn+'.jpg',M+4,y+4,wi-8,h-8)
                ty=y+(h-len(lines)*fs*1.35)/2+fs
                for j,l in enumerate(lines):put(M+wi+12,ty+j*fs*1.35,l,'reg',fs,INK)
            y+=h+gap
        elif kind in ('refs','file'):
            x=M;fs=10.1*ratio;ht=fs*1.55
            links=[refs[k] for k in s.split()] if kind=='refs' else [(s,None)]
            for label,lnk in links:
                fontname='bold' if lnk else 'mono'
                length=sw(label,fontname,fs)
                if x+length>W-M:x=M;y+=ht+2
                if draw:
                    put(x,y+fs,label,fontname,fs,TEAL)
                    if lnk:
                        rect(x,y+fs+2,length,.5,'#72A69B');urlbox(x,y,length,ht,lnk)
                x+=length+17
            y+=ht+gap*.35
        elif kind=='listing':
            if draw:listing(*s)
            y=774
        else:
            ws,rows=table(kind,bg)
            fs=font*(.87 if kind in ('credits','trouble','bom') else .91)
            if kind=='bom':fs=font*.90
            lh=fs*1.27
            for j,row in enumerate(rows):
                face='bold' if not j or (kind=='bom' and j==len(rows)-1) else 'reg'
                lines=[wrap(v[0] if type(v)==tuple else v,('bold' if type(v)==tuple else face),fs,width*U-17) for width,v in zip(ws,row)]
                h=max(len(l) for l in lines)*lh+(10 if kind in ['bom','build'] else 13)*ratio
                if draw:
                    rect(M,y,U,h,DEEP if j==0 else ICE if kind=='bom' and j==len(rows)-1 else '#EFF5F6' if j%2 else '#F9FAFA')
                    x=M
                    for k,(w,t,cell) in enumerate(zip(ws,lines,row)):
                        link=type(cell)==tuple
                        for z,ln in enumerate(t):put(x+8,y+(h-len(t)*lh)/2+fs+z*lh,ln,'bold' if link else face,fs,White if not j else TEAL if link else INK)
                        if link:urlbox(x+3,y,w*U-6,h,cell[1])
                        x+=U*w
                y+=h
            y+=gap
    return y
def book():
    global c
    path='output/pdf/Arduino-ESP32-'+lang.upper()+'.pdf'
    c=canvas.Canvas(path,pagesize=A4,pageCompression=1,invariant=1)
    c.setAuthor("WBSS");c.setTitle(tr('Arduino и ESP32-S3 · 8 практически проекта','Arduino to ESP32-S3 · 8 practical projects'))
    c.setSubject('Embedded systems / '+lang.upper())
    cover();contents();previous=-1
    for n,(idx,title,blocks) in enumerate(pages,3):
        c.bookmarkPage('p'+str(n))
        if idx!=previous:c.addOutlineEntry('%02d   '%idx+tr(*titles[idx]),'p'+str(n),level=0)
        if title!=tr(*titles[idx]):c.addOutlineEntry(title,'p'+str(n),level=1)
        previous=idx;head(idx,n,title)
        factor=1.04
        while flow(blocks,factor)>790 and factor>.7:factor-=.01
        end=flow(blocks,factor,True)
        print(lang,n,'%.2f'%factor,round(end),title)
        if end>793:raise ValueError((n,end))
        c.showPage()
    c.save()
def mm(t):return '[%s](%s)'%t if type(t)==tuple else str(t)
def gitdocs():
    group=defaultdict(list)
    for idx,title,items in bio(bg):
        g=group[int(idx)]
        g+=['## '+title]
        for kind,s in readgroups(items):
            if kind=='code':g+=['```text\n'+'\n'.join(s)+'\n```']
            elif kind in ['step','p']:g+=[s]
            elif kind=='lead':g+=['**'+s+'**']
            elif kind=='sub':g+=['### '+s]
            elif kind=='cap':g+=['_'+s+'_']
            elif kind=='note':g+=['> [!IMPORTANT]\n> '+s]
            elif kind=='photo':
                fn,cap=s.split('|');g+=['<img src="../../assets/photos/'+fn+'.jpg" width="270" alt="'+cap+'">',cap]
            elif kind=='pair':
                g+=[' '.join('<img src="../../assets/photos/'+p+'.jpg" width="40%" alt="'+('Arduino UNO' if p=='uno' else 'ESP32-S3')+'">' for p in s.split())]
            elif kind=='map':
                sketch(s,bg);g+=['!['+title+'](../../assets/maps/'+s+'-'+lang+'.svg)']
            elif kind=='screen':g+=['!['+title+'](../../assets/dashboard-'+lang+'.png)']
            elif kind=='refs':g+=[' · '.join(mm(refs[k]) for k in s.split())]
            elif kind in ['file','source']:
                g+=[mm((s,'../../'+s))]
                if kind=='source':g+=['```'+{'cs':'csharp','ino':'cpp','py':'python'}[s.rsplit('.',1)[1]]+'\n'+Path(s).read_text().rstrip()+'\n```']
            else:
                widths,rows=table(kind,bg)
                vals=['| '+' | '.join(mm(v) for v in x)+' |' for x in rows]
                vals.insert(1,'|'+' --- |'*len(widths));g+=['\n'.join(vals)]
    toc=[]
    for idx,items in group.items():
        name=slugs[idx]+'.md'
        title='%02d · '%idx+tr(*titles[idx])
        toc.append(mm((title,name)))
        top=mm((tr('Съдържание','Contents'),'README.md'))+' · '+mm((tr('English','Български'),'../'+('en' if bg else 'bg')+'/'+name))+' · '+mm(('PDF','../../output/pdf/Arduino-ESP32-'+lang.upper()+'.pdf'))
        bottom='   ·   '.join(mm((('← ' if k<idx else '→ ')+tr(*titles[k]),slugs[k]+'.md')) for k in (idx-1,idx+1) if 0<=k<len(slugs))
        Path('docs/'+lang+'/'+name).write_text('\n\n'.join(['# '+title,top]+items+[bottom])+'\n')
    Path('docs/'+lang+'/README.md').write_text('# Arduino → ESP32-S3\n\n'+mm((tr('Свали PDF','Download PDF'),'../../output/pdf/Arduino-ESP32-'+lang.upper()+'.pdf'))+' · [BG](../bg/) · [EN](../en/)\n\n'+'\n\n'.join(toc)+'\n\n'+mm((tr('Автори на снимките','Photo credits'),'../../CREDITS.md'))+'\n')
if __name__=='__main__':
    for bg in [True,False]:
        lang='bg' if bg else 'en'
        tr=lambda b,e:b if bg else e
        pages=expand(bg);gitdocs();book()
    Path('CREDITS.md').write_text('# Снимки / Photo credits\n\n'+
    'Оригиналите са от Wikimedia Commons. Снимките са преоразмерени и оптимизирани. Файловете с CC BY-SA остават под същия лиценз.\n\nWikimedia Commons originals, resized and optimised for print. CC BY-SA photos retain the same licence.\n\n'+
    '\n\n'.join('- [assets/photos/'+k+'.jpg](assets/photos/'+k+'.jpg) · '+mm((s,photoLink(s)))+' · '+au+' · '+(mm((li,'https://creativecommons.org/'+lk)) if lk else li) for k,s,au,li,lk in photos)+
    '\n\nСхемите и екранните снимки са част от курса. / Diagrams and dashboard screenshots were made for this course.\n')
