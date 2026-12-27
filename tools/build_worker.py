"""Copies the quiz code from tree.html and quiz.js into worker/worker.js. Run after any change to the quiz or relation code."""
import re,sys,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
html=(root/'tree.html').read_text(encoding='utf-8').replace('\r\n','\n')
# quiz.js loads right after the page's own script: read the two as one
html=re.sub(r'</script>\s*<script src="quiz\.js[^"]*"></script>',lambda m:(root/'quiz.js').read_text(encoding='utf-8').replace('\r\n','\n')+'</script>',html)
js=html[html.rindex('<script>')+8:] if 'function qzBuild' in html[html.rindex('<script>'):] else html[:html.index('function qzBuild')].rsplit('<script>',1)[1]+html[html.index('function qzBuild'):].split('</script>')[0]
def declared(line):
    """The further names a const or let line declares (the b in const a=1, b=2), not names used inside a function or string."""
    s=re.sub(r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|`(?:\\.|[^`\\])*`|/\*.*?\*/|//.*|(?<=[(,=:\[!&|?{};])/(?:\\.|\[(?:\\.|[^\]\\])*\]|[^/\\\[])+/""",'0',line)
    depth,names=0,[]
    for i,c in enumerate(s):
        if c in '([{': depth+=1
        elif c in ')]}': depth-=1
        elif c in ',;' and depth==0:
            m=re.match(r' *(?:(?:const|let) +)?([A-Za-z_$][\w$]*) *=(?![=>])',s[i+1:])
            if m: names.append(m[1])
    return names
blocks,cur={},None
for line in js.split('\n'):
    m=re.match(r'(?:async )?(?:function|const|let) +([A-Za-z_$][\w$]*)',line)
    if m: cur=m[1];blocks[cur]=[line];
    elif line[:1] in ('',' ','\t','}',']','/'): cur and blocks[cur].append(line)
    else: cur=None
    if m and not line.startswith(('function','async')) and 'document.' not in line:
        for extra in declared(line): blocks.setdefault('@'+extra,cur)
given={'P','BY','qzLoad'}
need,todo=set(),['qzBuild','qzAbout','qzPar','norm']
while todo:
    n=todo.pop()
    if isinstance(blocks.get('@'+n),str) and n not in blocks: n=blocks['@'+n]
    if n in need or n in given or n not in blocks: continue
    need.add(n)
    todo+=re.findall(r'[A-Za-z_$][\w$]*','\n'.join(blocks[n]))
code='\n'.join('\n'.join(blocks[n]).rstrip() for n in blocks if n in need)
gen=("/* QUIZ ENGINE START: made by tools/build_worker.py from tree.html. Do not edit by hand. */\n"
 "function quizMaker(people){\nlet P=[],BY={};const qzLoad=()=>({seen:[]});\n"+code+
 "\nP=people.map(norm);BY=Object.fromEntries(P.map(p=>[p.id,p]));\n"
 "return {make:(have,pid)=>({qs:qzBuild(have,have.length+1,pid),errors:QZ_ERRORS}),about:qzAbout};\n}\n/* the family links worked out for one request are kept for the next ones, while the tree is the same */\nlet QM=null,QMfor=null;\nfunction quizEngine(people){if(QMfor!==people){QM=quizMaker(people);QMfor=people}return QM}\n/* QUIZ ENGINE END */")
gen=re.sub(r"(?m)^function upLines\(", lambda m:"const UL=new Map();const upLines=a=>UL.get(a)||UL.set(a,upLines0(a)).get(a);\nfunction upLines0(", gen)
page=[l.strip()[:90] for l in gen.split('\n') if re.search(r'\bdocument\.|\bwindow\.|\$id\(',l)]
if page: sys.exit('Stopped: page code would be copied into the Worker, which has no page. Nothing was written.\n  '+'\n  '.join(page))
f=root/'worker'/'worker.js'
w=f.read_text(encoding='utf-8').replace('\r\n','\n')
w=re.sub(r'/\* QUIZ ENGINE START.*?QUIZ ENGINE END \*/',lambda m:gen,w,flags=re.S)
f.write_text(w,encoding='utf-8')
print(len(need),'pieces copied')
