from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from starlette.middleware.base import BaseHTTPMiddleware
import base64, binascii, secrets
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pathlib import Path
from typing import List, Optional
import sqlite3, json, os, re, requests, datetime
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / '.env')
# Use DB_PATH for persistent cloud storage (e.g. Render disk at /var/data).
DB = Path(os.getenv('DB_PATH', str(BASE / 'data' / 'careerforge.db'))).expanduser()
DB.parent.mkdir(parents=True, exist_ok=True)

class DemoAccessMiddleware(BaseHTTPMiddleware):
    """Optional shared HTTP Basic gate for a controlled public demo.

    This is not multi-user authentication: all authorised visitors share one
    profile/database. Never use it for confidential student information.
    """
    async def dispatch(self, request, call_next):
        # Render and infrastructure monitors must be able to reach the health endpoint.
        if request.url.path == '/api/health':
            return await call_next(request)
        expected_password = os.getenv('APP_ACCESS_PASSWORD', '')
        production = os.getenv('APP_ENV', '').lower() == 'production' or os.getenv('RENDER') == 'true'
        if production and not expected_password:
            return PlainTextResponse(
                'Demo access is not configured. Set APP_ACCESS_PASSWORD before enabling public access.',
                status_code=503
            )
        if expected_password:
            auth = request.headers.get('authorization', '')
            valid = False
            if auth.startswith('Basic '):
                try:
                    decoded = base64.b64decode(auth[6:], validate=True).decode('utf-8')
                    username, password = decoded.split(':', 1)
                    expected_username = os.getenv('APP_ACCESS_USERNAME', 'demo')
                    valid = secrets.compare_digest(username, expected_username) and secrets.compare_digest(password, expected_password)
                except (ValueError, UnicodeDecodeError, binascii.Error):
                    valid = False
            if not valid:
                return PlainTextResponse(
                    'Authentication required.',
                    status_code=401,
                    headers={'WWW-Authenticate': 'Basic realm="CareerForge AI Demo", charset="UTF-8"'}
                )
        return await call_next(request)

app = FastAPI(title='CareerForge AI', version='1.0.0', description='Evidence-led career intelligence prototype')
app.add_middleware(DemoAccessMiddleware)
app.mount('/static', StaticFiles(directory=BASE/'app'/'static'), name='static')

CAREERS = {
 'Software Developer': {'skills':['python','java','c++','data structures','algorithms','git','sql','api','testing','problem solving'], 'weights':[1.2,1,1,1.3,1.2,.7,.8,.8,.7,1]},
 'Full-Stack Developer': {'skills':['javascript','typescript','react','html','css','node.js','api','sql','git','python'], 'weights':[1.2,.8,1.2,.7,.7,1.1,1,.9,.7,.5]},
 'AI/ML Engineer': {'skills':['python','machine learning','statistics','pandas','numpy','scikit-learn','deep learning','sql','data analysis','git'], 'weights':[1.2,1.5,1.2,1,.9,1.2,1.1,.6,1,.5]},
 'Data Analyst': {'skills':['sql','excel','python','statistics','power bi','tableau','pandas','data visualization','communication','problem solving'], 'weights':[1.4,.8,.9,1.2,1.1,.9,1,1.2,.6,.5]},
 'Cybersecurity Analyst': {'skills':['networking','linux','python','cybersecurity','security','operating systems','sql','problem solving','cloud','git'], 'weights':[1.2,1.1,.7,1.5,1.4,.8,.4,.8,.6,.3]},
 'Cloud / DevOps Engineer': {'skills':['linux','docker','kubernetes','aws','azure','ci/cd','python','networking','git','monitoring'], 'weights':[1,1.1,1.2,1.2,.8,1.2,.7,.8,.7,.7]},
}
ALIASES = {'js':'javascript','ml':'machine learning','sklearn':'scikit-learn','c++':'c++','problem-solving':'problem solving','powerbi':'power bi','html5':'html','css3':'css'}

class Profile(BaseModel):
    name: str = 'Student'
    email: str = ''
    education: str = ''
    year: str = '2nd Year'
    interests: List[str] = []
    skills: List[str] = []
    target_role: str = ''
    github: str = ''

class Scenario(BaseModel):
    role: str
    added_skills: List[str] = []
    completed_projects: int = Field(default=0, ge=0, le=20)
    interview_practice_hours: int = Field(default=0, ge=0, le=200)

class InterviewAnswer(BaseModel):
    question: str
    answer: str
    role: str = 'Software Developer'


def conn():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init_db():
    with conn() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT NOT NULL, updated TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS assessments (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, score REAL, details TEXT, created TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS roadmap (id INTEGER PRIMARY KEY AUTOINCREMENT, item TEXT, done INTEGER DEFAULT 0, created TEXT)''')
init_db()

def norm(s):
    s=s.strip().lower(); return ALIASES.get(s,s)
def skill_list(items):
    out=[]
    for x in items:
        for y in re.split(r'[,;\n]', str(x)):
            y=norm(y)
            if y and y not in out: out.append(y)
    return out

def profile_data():
    with conn() as c:
        row=c.execute('SELECT data FROM profile WHERE id=1').fetchone()
    return json.loads(row['data']) if row else Profile().model_dump()

def career_scores(skills, interests=None):
    have=set(skill_list(skills)); scores=[]
    for role, spec in CAREERS.items():
        total=sum(spec['weights']); earned=sum(w for s,w in zip(spec['skills'],spec['weights']) if s in have)
        matched=[s for s in spec['skills'] if s in have]
        missing=[s for s in spec['skills'] if s not in have]
        score=round(100*earned/total) if total else 0
        scores.append({'role':role,'score':score,'matched':matched,'missing':missing,'coverage':f'{len(matched)}/{len(spec["skills"])}'})
    return sorted(scores,key=lambda x:x['score'],reverse=True)

@app.get('/', response_class=HTMLResponse)
def home(): return (BASE/'app'/'static'/'index.html').read_text(encoding='utf-8')

@app.get('/api/health')
def health(): return {'status':'ok','service':'CareerForge AI','time':datetime.datetime.now(datetime.timezone.utc).isoformat()}

@app.get('/api/profile')
def get_profile(): return profile_data()

@app.post('/api/profile')
def save_profile(p:Profile):
    data=p.model_dump(); data['skills']=skill_list(data['skills'])
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with conn() as c: c.execute('INSERT INTO profile(id,data,updated) VALUES(1,?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data, updated=excluded.updated',(json.dumps(data),now))
    return {'saved':True,'profile':data,'updated':now}

@app.get('/api/careers')
def careers():
    p=profile_data(); return {'recommendations':career_scores(p.get('skills',[]))}

@app.post('/api/resume')
async def resume(file:UploadFile=File(...)):
    if not file.filename.lower().endswith(('.pdf','.txt','.docx')): raise HTTPException(400,'Upload PDF, DOCX or TXT only.')
    raw=await file.read()
    if len(raw)>5*1024*1024: raise HTTPException(413,'Maximum resume size is 5 MB.')
    text=''
    try:
        if file.filename.lower().endswith('.pdf'):
            import fitz
            doc=fitz.open(stream=raw,filetype='pdf'); text='\n'.join(p.get_text() for p in doc)
        elif file.filename.lower().endswith('.docx'):
            from docx import Document
            import io
            d=Document(io.BytesIO(raw)); text='\n'.join(p.text for p in d.paragraphs)
        else: text=raw.decode('utf-8',errors='ignore')
    except Exception as e: raise HTTPException(400,f'Could not read file: {e}')
    found=[]
    corpus=text.lower()
    for spec in CAREERS.values():
        for s in spec['skills']:
            if re.search(r'(?<![a-z0-9+#])'+re.escape(s)+r'(?![a-z0-9+#])',corpus) and s not in found: found.append(s)
    p=profile_data(); merged=skill_list(p.get('skills',[])+found); p['skills']=merged
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with conn() as c:
        c.execute('INSERT INTO profile(id,data,updated) VALUES(1,?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data, updated=excluded.updated',(json.dumps(p),now))
        c.execute('INSERT INTO assessments(kind,score,details,created) VALUES(?,?,?,?)',('resume_skill_extraction',len(found),json.dumps({'filename':file.filename,'extracted':found,'characters':len(text)}),now))
    return {'filename':file.filename,'characters':len(text),'extracted_skills':found,'profile_skills':merged,'note':'Skill extraction is keyword-based in this MVP; review and correct the extracted skills.'}

@app.post('/api/github')
def github_analysis(payload:dict):
    username=(payload.get('username') or '').strip().replace('https://github.com/','').strip('/').split('/')[0]
    if not re.fullmatch(r'[A-Za-z0-9-]{1,39}',username): raise HTTPException(400,'Enter a valid public GitHub username.')
    headers={'Accept':'application/vnd.github+json','User-Agent':'CareerForge-AI'}
    if os.getenv('GITHUB_TOKEN'): headers['Authorization']='Bearer '+os.getenv('GITHUB_TOKEN')
    try:
        u=requests.get(f'https://api.github.com/users/{username}',headers=headers,timeout=12)
        if u.status_code==404: raise HTTPException(404,'GitHub user not found.')
        u.raise_for_status(); user=u.json()
        r=requests.get(f'https://api.github.com/users/{username}/repos?sort=updated&per_page=100',headers=headers,timeout=12); r.raise_for_status(); repos=r.json()
    except HTTPException: raise
    except Exception as e: raise HTTPException(502,f'GitHub API unavailable: {e}')
    langs={}; topics=set(); project_evidence=[]
    for repo in repos:
        lang=repo.get('language')
        if lang: langs[lang]=langs.get(lang,0)+1
        topics.update(repo.get('topics',[]))
        if not repo.get('fork') and (repo.get('description') or repo.get('topics')):
            project_evidence.append({'name':repo['name'],'description':repo.get('description') or 'No description','language':lang,'stars':repo.get('stargazers_count',0),'url':repo.get('html_url')})
    mapping={'Python':'python','JavaScript':'javascript','TypeScript':'typescript','C++':'c++','Java':'java','HTML':'html','CSS':'css','Jupyter Notebook':'python','Go':'go','Rust':'rust'}
    detected=[mapping[k] for k in langs if k in mapping]
    p=profile_data(); p['skills']=skill_list(p.get('skills',[])+detected)
    with conn() as c:
        c.execute('INSERT INTO profile(id,data,updated) VALUES(1,?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data, updated=excluded.updated',(json.dumps(p),datetime.datetime.now(datetime.timezone.utc).isoformat()))
    return {'user':{'login':user['login'],'name':user.get('name'),'bio':user.get('bio'),'public_repos':user.get('public_repos'),'followers':user.get('followers'),'profile_url':user.get('html_url')},'languages':langs,'topics':sorted(topics),'project_evidence':project_evidence[:12],'detected_skills':detected,'limitations':'Public repository metadata only. This does not inspect code quality or prove proficiency.'}

@app.post('/api/roadmap/generate')
def generate_roadmap(payload:dict):
    role=payload.get('role') or profile_data().get('target_role') or 'Software Developer'
    if role not in CAREERS: raise HTTPException(400,'Choose a supported career role.')
    p=profile_data(); result=next(x for x in career_scores(p.get('skills',[])) if x['role']==role)
    items=[]
    for skill in result['missing'][:8]:
        items.append({'title':f'Learn {skill.title()}','description':f'Build a small practical exercise demonstrating {skill}.','category':'skill','duration':'2–4 hours'})
    items += [{'title':'Build one portfolio project','description':f'Create a deployed project that demonstrates at least three {role} skills.','category':'project','duration':'1 week'}, {'title':'Practise a role-specific interview','description':f'Complete 10 questions for {role} and review weak answers.','category':'interview','duration':'2 hours'}]
    with conn() as c:
        c.execute('DELETE FROM roadmap')
        for it in items: c.execute('INSERT INTO roadmap(item,done,created) VALUES(?,0,?)',(json.dumps(it),datetime.datetime.now(datetime.timezone.utc).isoformat()))
    return {'role':role,'current_match':result['score'],'items':items,'message':'Roadmap generated from the gaps in your current skill profile.'}

@app.get('/api/roadmap')
def get_roadmap():
    with conn() as c: rows=c.execute('SELECT id,item,done FROM roadmap ORDER BY id').fetchall()
    return {'items':[{'id':r['id'],**json.loads(r['item']),'done':bool(r['done'])} for r in rows]}

@app.post('/api/roadmap/{item_id}/toggle')
def toggle_item(item_id:int):
    with conn() as c:
        row=c.execute('SELECT done FROM roadmap WHERE id=?',(item_id,)).fetchone()
        if not row: raise HTTPException(404,'Roadmap item not found.')
        new=0 if row['done'] else 1; c.execute('UPDATE roadmap SET done=? WHERE id=?',(new,item_id))
    return {'id':item_id,'done':bool(new)}

QUESTIONS={'Software Developer':['Explain the difference between an array and a linked list.','What is time complexity? Explain with an example.','How would you debug a function that returns incorrect output?'],'AI/ML Engineer':['What is overfitting and how can you reduce it?','Explain the difference between classification and regression.','Why do we split data into training and test sets?'],'Full-Stack Developer':['What happens when a browser requests a web page?','Explain REST APIs and HTTP status codes.','How would you prevent SQL injection?'],'Data Analyst':['What is the difference between WHERE and HAVING in SQL?','How would you handle missing values?','Explain correlation versus causation.']}
@app.get('/api/interview/questions')
def interview_questions(role:str='Software Developer'):
    return {'role':role,'questions':QUESTIONS.get(role,QUESTIONS['Software Developer'])}

@app.post('/api/interview/evaluate')
def evaluate_answer(a:InterviewAnswer):
    words=set(re.findall(r'[a-zA-Z+#]+',a.answer.lower())); qwords=set(re.findall(r'[a-zA-Z+#]+',a.question.lower()))
    useful={'because','example','complexity','memory','time','tradeoff','approach','therefore','implementation','testing','edge','case','data','model','training','validation','security','index','performance'}
    signals=len(words & useful); length=len(words)
    score=min(100, max(10, round(min(length/65,1)*55 + min(signals/5,1)*30 + (15 if length>=35 else 0))))
    if length<12: feedback='Your answer is too brief. Define the concept, explain how it works, and give an example.'
    elif signals<2: feedback='Add technical reasoning, trade-offs, and a concrete example. Avoid listing terms without explaining them.'
    else: feedback='Good starting structure. Strengthen it with a precise example, edge cases, and the trade-offs of your approach.'
    result={'score':score,'word_count':length,'feedback':feedback,'rubric':'Heuristic practice feedback based on answer depth and explanation signals; not a validated assessment of interview performance.'}
    with conn() as c: c.execute('INSERT INTO assessments(kind,score,details,created) VALUES(?,?,?,?)',('interview_answer',score,json.dumps({'question':a.question,'role':a.role,'feedback':feedback}),datetime.datetime.now(datetime.timezone.utc).isoformat()))
    return result

@app.post('/api/digital-twin/simulate')
def simulate(s:Scenario):
    p=profile_data(); current=next((x for x in career_scores(p.get('skills',[])) if x['role']==s.role),None)
    if not current: raise HTTPException(400,'Unsupported career role.')
    future=career_scores(p.get('skills',[])+s.added_skills)
    projected=next(x for x in future if x['role']==s.role)
    # Project/interview effort is shown separately; not converted into a fake skill-match gain.
    return {'role':s.role,'current_match':current['score'],'scenario_skill_match':projected['score'],'delta':projected['score']-current['score'],'added_skills':skill_list(s.added_skills),'projects_planned':s.completed_projects,'interview_practice_hours':s.interview_practice_hours,'interpretation':'The score changes only when you add relevant skills. Planned projects and practice hours are displayed as commitments, not converted into unsupported predicted placement gains.'}

@app.get('/api/summary')
def summary():
    p=profile_data(); scores=career_scores(p.get('skills',[]))
    with conn() as c:
        total=c.execute('SELECT COUNT(*) n FROM roadmap').fetchone()['n']; done=c.execute('SELECT COUNT(*) n FROM roadmap WHERE done=1').fetchone()['n']
        assessments=c.execute('SELECT COUNT(*) n FROM assessments').fetchone()['n']
    return {'profile':p,'top_careers':scores[:3],'roadmap':{'total':total,'done':done},'assessment_count':assessments,'updated_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
