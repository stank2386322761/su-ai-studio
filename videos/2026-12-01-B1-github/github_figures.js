/* GitHub 界面示意图（800×500）。镜头里用 "type":"fig","fig":"repo" 引用。正式版可改用真实截图："img":"shots/repo.png","size":[宽,高] */
(()=>{
const R=(x,y,w,h,f='#fff',s='#d0d7de',rx=6,ex='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${f}" stroke="${s}" ${ex}/>`;
const T=(x,y,t,o={})=>`<text x="${x}" y="${y}" font-size="${o.s||14}" fill="${o.c||'#1f2328'}" font-weight="${o.w||400}" text-anchor="${o.a||'start'}"${o.m?' font-family="ui-monospace,Menlo,Consolas,monospace"':''}>${t}</text>`;
const C=(x,y,r,f)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}"/>`;
const L=(x1,y1,x2,y2,s='#d0d7de')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${s}"/>`;
const BTN=(x,y,w,h,label,k='plain',s=13)=>{
  const st={plain:['#f6f8fa','#d0d7de','#1f2328'],green:['#1f883d','#1a7f37','#fff'],dark:['#24292f','#24292f','#fff'],blue:['#0969da','#0969da','#fff']}[k];
  return R(x,y,w,h,st[0],st[1],6)+T(x+w/2,y+h/2+s*0.36,label,{s,c:st[2],w:600,a:'middle'});
};
const HL=()=>'';
const win=(url,body,extra='')=>`<svg viewBox="0 0 800 500" xmlns="http://www.w3.org/2000/svg">${R(1,1,798,498,'#fff','#c4ccd6',12)}<path d="M1 13a12 12 0 0 1 12-12h774a12 12 0 0 1 12 12v31H1z" fill="#eef1f5"/>${C(22,22,6,'#ff5f57')}${C(40,22,6,'#febc2e')}${C(58,22,6,'#28c840')}${R(90,10,560,24,'#fff','#d5dbe3',12)}${T(108,27,url,{s:13,c:'#57606a'})}<g transform="translate(0,44)">${body}</g>${extra}</svg>`;
const plainSvg=(body)=>`<svg viewBox="0 0 800 500" xmlns="http://www.w3.org/2000/svg">${R(1,1,798,498,'#f3f6fc','#c4ccd6',12)}${body}</svg>`;
const hdr=()=>R(0,0,800,48,'#f6f8fa','none',0)+L(0,48,800,48)+C(26,24,12,'#1f2328')+T(46,29,'GitHub',{s:15,w:700})+R(300,12,240,26,'#fff','#d0d7de',6)+T(312,30,'Type / to search',{s:12,c:'#8c959f'})+C(770,24,13,'#bcd3f5');
const folder=(x,y)=>`<path d="M${x} ${y}h6l2 2h8v10h-16z" fill="#54aeff"/>`;
const file=(x,y)=>`<path d="M${x} ${y}h9l4 4v12h-13z" fill="none" stroke="#8c959f" stroke-width="1.4"/>`;
const repoTop=()=>hdr()+R(24,68,16,20,'none','#57606a',2)+T(48,84,'localsend',{s:18,c:'#0969da'})+T(136,84,'/',{s:18,c:'#57606a'})+T(150,84,'localsend',{s:18,c:'#0969da',w:700})+R(278,70,52,20,'#fff','#d0d7de',10)+T(304,84,'Public',{s:11,c:'#57606a',a:'middle'})+BTN(470,66,90,28,'Watch 120')+BTN(566,66,92,28,'Fork 1.2k')+BTN(664,66,116,28,'☆ Star 15.3k')+T(36,124,'&lt;&gt; Code',{w:600})+R(28,132,72,3,'#fd8c73','none',1)+T(118,124,'Issues 86',{c:'#57606a'})+T(204,124,'Pull requests 12',{c:'#57606a'})+T(336,124,'Actions',{c:'#57606a'})+T(406,124,'Wiki',{c:'#57606a'})+L(0,136,800,136);
const fileList=(fade)=>{
  const rows=[['docs','add tutorial','3 weeks ago',1],['src','fix export bug','2 days ago',1],['assets','new icons','last month',1],['README.md','update README','2 days ago',0],['LICENSE','Initial commit','last year',0]];
  let s=R(24,188,502,190,'#fff','#d0d7de',8)+R(24,188,502,34,'#f6f8fa','#d0d7de',8)+C(42,205,8,'#bcd3f5')+T(58,210,'localsend  update README',{s:12,c:'#57606a'})+T(512,210,'2 days ago',{s:12,c:'#57606a',a:'end'});
  rows.forEach((r,i)=>{const y=222+i*31;s+=(i?L(24,y,526,y):'')+(r[3]?folder(40,y+10):file(41,y+8))+T(66,y+21,r[0],{s:13})+T(210,y+21,r[1],{s:12,c:'#57606a'})+T(512,y+21,r[2],{s:12,c:'#57606a',a:'end'});});
  return fade?`<g opacity=".35">${s}</g>`:s;
};

/* ---------- 每张配图 ---------- */
const F={
open:{t:'打开 GitHub',leg:['地址栏输入 github.com，按回车','已经有账号：点 Sign in 登录','还没有账号：点 Sign up 注册'],
svg:()=>win('github.com',
  R(0,0,800,456,'#0d1117','none',0)+C(28,26,12,'#fff')+T(48,31,'GitHub',{s:16,c:'#fff',w:700})+
  [['Platform ▾',130],['Solutions ▾',222],['Resources ▾',318],['Open Source ▾',416],['Pricing',530]].map(([t,x])=>T(x,31,t,{s:13,c:'#c9d1d9'})).join('')+
  T(640,31,'Sign in',{s:14,c:'#fff',a:'middle'})+R(690,12,86,30,'none','#fff',6)+T(733,32,'Sign up',{s:14,c:'#fff',a:'middle'})+
  R(180,140,440,30,'#e6edf3','none',6)+R(230,182,340,30,'#e6edf3','none',6)+R(260,232,280,12,'#57606a','none',6)+
  R(220,286,230,42,'#fff','#d0d7de',6)+T(236,312,'Enter your email',{s:13,c:'#8c959f'})+BTN(460,286,140,42,'Sign up for GitHub','green',13)+
  HL(606,10,68,32,'2')+HL(684,6,98,42,'3'),
  HL(86,6,568,32,'1'))},
signup:{t:'注册账号',leg:['填邮箱、设密码、起用户名（英文字母、数字、短横线）','点 Continue 继续','按提示完成人机验证','去邮箱找 GitHub 发来的验证码，填进来'],
svg:()=>win('github.com/signup',
  R(0,0,800,456,'#f6f8fa','none',0)+R(60,20,360,416,'#fff','#d0d7de',10)+T(240,60,'Sign up to GitHub',{s:20,w:700,a:'middle'})+
  BTN(90,80,300,32,'Continue with Google')+BTN(90,120,300,32,'Continue with Apple')+T(240,174,'or',{c:'#8c959f',a:'middle'})+
  T(90,204,'Email*',{s:13,w:600})+R(90,211,300,30)+T(90,262,'Password*',{s:13,w:600})+R(90,269,300,30)+T(90,320,'Username*',{s:13,w:600})+R(90,327,300,30)+T(102,347,'localsend',{s:13})+
  BTN(90,380,300,36,'Continue ›','dark',14)+
  R(450,20,300,416,'#fff','#d0d7de',10)+T(600,58,'Verify your account',{s:16,w:700,a:'middle'})+
  [0,1,2,3,4,5].map(i=>R(498+(i%3)*72,74+Math.floor(i/3)*66,62,56,i===4?'#ddf4ff':'#eaeef2',i===4?'#0969da':'#d0d7de',6)).join('')+
  T(600,224,'Confirm your email',{s:16,w:700,a:'middle'})+T(600,246,'Enter the code sent to your email',{s:12,c:'#57606a',a:'middle'})+
  [3,8,1,5,0,7,2,6].map((d,i)=>R(478+i*31,264,26,36)+T(491+i*31,288,d,{s:16,w:700,a:'middle'})).join('')+BTN(478,320,244,34,'Continue','dark')+
  HL(82,194,316,172,'1')+HL(82,372,316,52,'2')+HL(470,40,260,164,'3')+HL(470,206,260,158,'4'))},
signin:{t:'登录',leg:['输入用户名或邮箱，再输入密码','点绿色 Sign in','忘记密码点这里，用邮箱重置'],
svg:()=>win('github.com/login',
  R(0,0,800,456,'#f6f8fa','none',0)+C(400,40,18,'#1f2328')+T(400,92,'Sign in to GitHub',{s:22,w:700,a:'middle'})+
  R(250,110,300,226,'#fff','#d0d7de',8)+T(270,142,'Username or email address',{s:13,w:600})+R(270,150,260,30)+T(282,170,'localsend',{s:13})+
  T(270,206,'Password',{s:13,w:600})+T(530,206,'Forgot password?',{s:12,c:'#0969da',a:'end'})+R(270,214,260,30)+T(282,234,'••••••••',{s:13})+
  BTN(270,262,260,34,'Sign in','green',14)+T(400,320,'Sign in with a passkey',{s:13,c:'#0969da',a:'middle'})+
  R(250,350,300,48,'#fff','#d0d7de',8)+T(400,379,'New to GitHub? Create an account',{s:13,a:'middle'})+
  HL(262,128,276,124,'1')+HL(262,254,276,50,'2')+HL(424,190,114,24,'3'))},
repo:{t:'认识项目页面',leg:['作者 / 项目名：这个项目叫什么、是谁做的','Star 数：越多越受欢迎，点它可以收藏','文件列表：项目里的所有文件','绿色 Code 按钮：下载就靠它','About：一句话介绍这个项目是干嘛的','Releases：打包好的安装包在这里','README：项目说明书，往下滑就能看到'],
svg:()=>win('github.com/localsend/localsend',
  repoTop()+BTN(24,150,70,28,'main ▾')+BTN(326,150,90,28,'Go to file')+BTN(426,150,100,28,'&lt;&gt; Code ▾','green')+fileList()+
  R(24,388,502,64,'#fff','#d0d7de',8)+T(40,410,'README',{s:12,w:600,c:'#57606a'})+L(24,420,526,420)+T(40,444,'localsend',{s:18,w:700})+
  T(552,166,'About',{s:15,w:700})+T(552,190,'一个帮你自动剪视频的小工具',{s:13})+
  ['video','ai','python'].map((t,i)=>R(552+i*58,202,52,20,'#ddf4ff','none',10)+T(578+i*58,216,t,{s:11,c:'#0969da',w:600,a:'middle'})).join('')+
  ['Readme','MIT license','15.3k stars','120 watching','1.2k forks'].map((t,i)=>T(552,248+i*17,'· '+t,{s:12,c:'#57606a'})).join('')+
  L(552,336,780,336)+T(552,360,'Releases 12',{s:15,w:700})+T(552,386,'v2.1.0',{s:13,w:600})+R(604,373,50,18,'#fff','#1f883d',9)+T(629,386,'Latest',{s:11,c:'#1a7f37',w:600,a:'middle'})+T(552,406,'3 days ago',{s:12,c:'#57606a'})+
  HL(28,62,308,36,'1')+HL(658,58,128,42,'2')+HL(18,188,514,196,'3')+HL(420,144,112,40,'4')+HL(546,144,236,186,'5')+HL(546,340,236,76,'6')+HL(18,384,514,68,'7'))},
codedl:{t:'下载方法一：Download ZIP',leg:['点绿色 Code 按钮','点 Download ZIP，浏览器就开始下载','下载的是压缩包：Windows 右键「全部解压缩」，Mac 双击'],
svg:()=>win('github.com/localsend/localsend',
  repoTop()+BTN(24,150,70,28,'main ▾')+BTN(326,150,90,28,'Go to file')+BTN(426,150,100,28,'&lt;&gt; Code ▾','green')+fileList(true)+
  R(330,184,450,250,'#fff','#d0d7de',10,'filter="drop-shadow(0 6px 14px rgba(0,0,0,.15))"')+T(352,212,'Local',{s:14,w:600})+R(346,220,48,3,'#fd8c73','none',1)+T(420,212,'Codespaces',{s:14,c:'#57606a'})+L(330,224,780,224)+
  T(352,250,'Clone',{s:13,w:700})+T(352,272,'HTTPS',{s:12,w:600})+T(406,272,'SSH',{s:12,c:'#57606a'})+T(446,272,'GitHub CLI',{s:12,c:'#57606a'})+
  R(352,282,370,28,'#f6f8fa')+T(362,301,'https://github.com/localsend/localsend.git',{s:11,m:1})+R(728,282,34,28)+R(738,290,10,12,'none','#57606a',2)+
  L(330,322,780,322)+T(352,346,'Open with GitHub Desktop',{s:13})+L(330,362,780,362)+R(352,376,14,18,'none','#57606a',2)+T(376,390,'Download ZIP',{s:14,w:700})+
  R(30,300,270,130,'#f3f6fc','#c9d3e6',10)+R(52,326,44,56,'#ffd23f','#d4a800',4)+T(74,360,'ZIP',{s:12,w:700,a:'middle'})+T(74,400,'localsend.zip',{s:10,c:'#57606a',a:'middle'})+
  T(150,358,'→',{s:26,c:'#2f6bff',a:'middle'})+`<path d="M196 330h26l8 8h40v44h-74z" fill="#54aeff"/>`+T(233,400,'localsend',{s:10,c:'#57606a',a:'middle'})+T(165,420,'右键 → 全部解压缩',{s:12,w:700,c:'#2f6bff',a:'middle'})+
  HL(420,144,112,40,'1')+HL(340,366,430,38,'2')+HL(24,294,282,142,'3'))},
releases:{t:'下载方法二：Releases 安装包',leg:['点开 Assets（附件）','按系统选：Windows 选 .exe，Mac 选 .dmg','Source code 是源代码，不是安装包，小白一般不用下'],
svg:()=>win('github.com/localsend/localsend/releases',
  hdr()+T(24,86,'Releases',{s:22,w:700})+R(24,100,752,346,'#fff','#d0d7de',8)+T(44,136,'v2.1.0',{s:22,w:700})+R(130,118,56,22,'#fff','#1f883d',11)+T(158,134,'Latest',{s:12,c:'#1a7f37',w:600,a:'middle'})+
  T(44,160,'localsend released this 3 days ago',{s:12,c:'#57606a'})+R(44,174,420,8,'#e6eaef','none',4)+R(44,190,360,8,'#e6eaef','none',4)+
  T(44,228,'▾ Assets',{s:15,w:700})+R(112,214,22,18,'#eaeef2','none',9)+T(123,227,'5',{s:11,w:600,a:'middle'})+R(44,240,712,190,'#fff','#d0d7de',6)+
  [['localsend-2.1.0-setup.exe','68.2 MB'],['localsend-2.1.0.dmg','71.5 MB'],['localsend-2.1.0.AppImage','70.1 MB'],['Source code (zip)',''],['Source code (tar.gz)','']].map((r,i)=>{const y=240+i*38;return (i?L(44,y,756,y):'')+file(62,y+12)+T(86,y+25,r[0],{s:13,w:i<3?600:400,c:i<3?'#0969da':'#57606a'})+T(740,y+25,r[1],{s:12,c:'#57606a',a:'end'});}).join('')+
  HL(36,208,108,32,'1')+HL(40,242,720,76,'2')+HL(40,354,720,76,'3',1))},
readme:{t:'看说明书 README',leg:['Installation：怎么安装','Usage：怎么使用','Demo / 在线体验：有的话直接点开就能用','看不懂英文：页面上右键 →「翻译成中文」'],
svg:()=>win('github.com/localsend/localsend',
  R(24,16,600,428,'#fff','#d0d7de',8)+T(44,42,'README',{s:13,w:600})+T(120,42,'MIT license',{s:13,c:'#57606a'})+L(24,54,624,54)+
  T(44,94,'localsend',{s:26,w:700})+L(44,106,604,106)+R(44,118,92,20,'#2da44e','none',3)+T(90,132,'build passing',{s:11,c:'#fff',a:'middle'})+R(142,118,80,20,'#0969da','none',3)+T(182,132,'license MIT',{s:11,c:'#fff',a:'middle'})+
  T(44,164,'一个帮你自动剪视频的小工具。',{s:14})+
  T(44,200,'Installation',{s:18,w:700})+R(44,212,560,36,'#f6f8fa','none',6)+T(60,235,'pip install localsend',{s:13,m:1})+
  T(44,286,'Usage',{s:18,w:700})+R(44,298,560,36,'#f6f8fa','none',6)+T(60,321,'localsend --input video.mp4',{s:13,m:1})+
  T(44,372,'Demo',{s:18,w:700})+T(44,398,'在线体验：https://localsend.example.com',{s:13,c:'#0969da'})+
  R(640,120,148,186,'#fff','#c4ccd6',8,'filter="drop-shadow(0 6px 14px rgba(0,0,0,.15))"')+
  ['返回','前进','重新加载','','翻译成中文（简体）','查看网页源代码'].map((t,i)=>{const y=132+i*28;return t?(i===4?R(646,y,136,26,'#e8f0fe','none',4):'')+T(658,y+18,t,{s:12,w:i===4?700:400}):L(650,y+13,778,y+13);}).join('')+
  HL(36,180,576,76,'1')+HL(36,266,576,76,'2')+HL(36,352,576,58,'3')+HL(640,240,150,36,'4'))},
search:{t:'用搜索框找项目',leg:['在搜索框输入关键词，按回车','左边点 Repositories，只看项目','选编程语言（不懂可以不选）','排序改成 Most stars，最受欢迎的排最前'],
svg:()=>win('github.com/search?q=video+editor&amp;type=repositories',
  R(0,0,800,48,'#f6f8fa','none',0)+L(0,48,800,48)+C(26,24,12,'#1f2328')+R(220,10,360,28,'#fff','#0969da',6)+T(234,29,'video editor',{s:13})+C(770,24,13,'#bcd3f5')+
  T(20,82,'Filter by',{s:14,w:700})+['Code','Repositories','Issues','Pull requests','Users'].map((t,i)=>(i===1?R(14,94+i*30,184,28,'#ddf4ff','none',6):'')+T(30,113+i*30,t,{s:13,w:i===1?700:400})).join('')+
  T(20,262,'Languages',{s:14,w:700})+[['Python','#3572A5'],['JavaScript','#f1e05a'],['TypeScript','#3178c6'],['C++','#f34b7d']].map((l,i)=>C(32,284+i*28,6,l[1])+T(46,289+i*28,l[0],{s:13})).join('')+
  T(224,82,'2.4k results',{s:16,w:700})+BTN(620,64,160,28,'Sort by: Best match ▾')+
  [['someone/video-editor','开源视频剪辑软件，支持多轨道','Python','12.3k','2 days ago'],['openclip/clipper','AI 自动剪辑短视频','TypeScript','8.1k','5 days ago'],['cutlab/cutlab','简单好用的剪辑工具','C++','5.6k','last week']].map((r,i)=>{const y=104+i*110;return R(224,y,556,98,'#fff','#d0d7de',8)+T(240,y+28,r[0],{s:15,w:600,c:'#0969da'})+T(240,y+52,r[1],{s:13,c:'#57606a'})+T(240,y+80,'● '+r[2]+'     ☆ '+r[3]+'     Updated '+r[4],{s:12,c:'#57606a'});}).join('')+
  R(600,96,180,136,'#fff','#d0d7de',8,'filter="drop-shadow(0 6px 14px rgba(0,0,0,.15))"')+['Best match','Most stars','Most forks','Recently updated'].map((t,i)=>(i===1?R(606,134,168,28,'#ddf4ff','none',4):'')+T(618,118+i*32+5,t,{s:13,w:i===1?700:400})).join('')+
  HL(212,4,376,40,'1')+HL(10,120,192,34,'2')+HL(10,244,192,140,'3')+HL(600,128,180,40,'4'))},
trending:{t:'看热门榜 Trending',leg:['选时间：Today（今天）/ This week（本周）/ This month（本月）','右边的数字：这段时间新增了多少 Star，涨得越快越火'],
svg:()=>win('github.com/trending',
  hdr()+T(400,92,'Trending',{s:26,w:700,a:'middle'})+R(24,118,752,326,'#fff','#d0d7de',8)+R(24,118,752,46,'#f6f8fa','#d0d7de',8)+
  BTN(38,127,100,28,'Repositories','blue',12)+T(162,146,'Developers',{s:13,c:'#57606a'})+T(430,146,'Language: Any ▾',{s:12,c:'#57606a'})+R(612,127,150,28,'#fff','#d0d7de',6)+T(687,146,'Date range: Today ▾',{s:12,w:600,a:'middle'})+
  [['someone / ai-video','用一句话生成视频','Python','23,456','1,234'],['devteam / fast-notes','本地优先的笔记软件','TypeScript','15,021','876'],['bob / tiny-llm','在笔记本上跑的小模型','C++','9,870','652'],['alice / photo-fix','老照片一键修复','Python','7,412','430']].map((r,i)=>{const y=164+i*70;return (i?L(24,y,776,y):'')+T(44,y+26,r[0],{s:15,w:600,c:'#0969da'})+T(44,y+46,r[1],{s:12,c:'#57606a'})+T(44,y+62,'● '+r[2]+'     ☆ '+r[3],{s:11,c:'#57606a'})+T(756,y+62,'☆ '+r[4]+' stars today',{s:12,w:700,c:'#1f2328',a:'end'});}).join('')+
  HL(606,122,162,38,'1')+HL(612,208,160,232,'2'))},
star:{t:'Star 收藏和 Fork 复制',leg:['点 Star 收藏，变成 Starred 就成功了','以后在右上角头像 → Your stars 里找回来','Fork：把项目复制一份到自己名下'],
svg:()=>plainSvg(
  T(60,70,'点之前',{s:14,c:'#57606a'})+R(60,84,240,52,'#f6f8fa','#d0d7de',8)+T(180,117,'☆ Star   15.3k',{s:18,w:600,a:'middle'})+
  T(180,170,'↓ 点一下',{s:14,c:'#2f6bff',w:700,a:'middle'})+T(60,206,'点之后',{s:14,c:'#57606a'})+R(60,220,240,52,'#f6f8fa','#d0d7de',8)+T(180,253,'<tspan fill="#d4a017">★</tspan> Starred   15.3k',{s:18,w:600,a:'middle'})+
  R(60,340,240,52,'#f6f8fa','#d0d7de',8)+T(180,373,'⑂ Fork   1.2k',{s:18,w:600,a:'middle'})+T(60,420,'复制一份到自己账号下',{s:13,c:'#57606a'})+
  C(740,52,16,'#bcd3f5')+R(480,80,280,320,'#fff','#d0d7de',10,'filter="drop-shadow(0 6px 14px rgba(0,0,0,.12))"')+T(500,110,'Signed in as',{s:12,c:'#57606a'})+T(500,130,'localsend',{s:14,w:700})+L(480,146,760,146)+
  ['Your profile','Your repositories','Your stars','Your projects','Settings','Sign out'].map((t,i)=>{const y=150+i*40;return (i===2?R(486,y+4,268,32,'#ddf4ff','none',6):'')+T(504,y+25,t,{s:14,w:i===2?700:400});}).join('')+
  HL(52,212,256,68,'1')+HL(482,228,276,40,'2')+HL(52,332,256,68,'3'))},
clone:{t:'Clone：命令行 / GitHub Desktop',leg:['命令行：装好 Git 后输入 git clone 加项目地址，以后用 git pull 更新','图形界面：GitHub Desktop 里填地址，点 Clone，不用敲命令'],
svg:()=>plainSvg(
  R(20,40,370,420,'#0d1117','#30363d',10)+C(40,58,5,'#ff5f57')+C(56,58,5,'#febc2e')+C(72,58,5,'#28c840')+
  T(36,100,'$ git clone',{s:13,c:'#7ee787',m:1})+T(36,120,'https://github.com/localsend/',{s:12,c:'#e6edf3',m:1})+T(36,138,'localsend.git',{s:12,c:'#e6edf3',m:1})+
  T(36,170,"Cloning into 'localsend'...",{s:12,c:'#8b949e',m:1})+T(36,190,'done.',{s:12,c:'#8b949e',m:1})+T(36,230,'$ cd localsend',{s:13,c:'#7ee787',m:1})+
  T(36,270,'# 以后作者更新了：',{s:12,c:'#8b949e'})+T(36,292,'$ git pull',{s:13,c:'#7ee787',m:1})+T(205,440,'命令行',{s:14,c:'#8b949e',w:700,a:'middle'})+
  R(410,40,370,420,'#fff','#d0d7de',10)+R(410,40,370,36,'#24292f','none',10)+T(430,64,'GitHub Desktop',{s:13,c:'#fff',w:600})+
  T(430,110,'Clone a repository',{s:17,w:700})+T(430,144,'GitHub.com',{s:12,c:'#57606a'})+T(530,144,'Enterprise',{s:12,c:'#57606a'})+T(620,144,'URL',{s:12,w:700,c:'#0969da'})+R(616,150,34,3,'#0969da','none',1)+L(430,154,760,154)+
  T(430,190,'Repository URL',{s:13,w:600})+R(430,200,330,30)+T(440,220,'https://github.com/localsend/localsend',{s:11,m:1})+
  T(430,264,'Local path',{s:13,w:600})+R(430,274,330,30)+T(440,294,'C:\\Users\\你\\Documents\\GitHub',{s:11,m:1})+
  BTN(560,380,90,34,'Cancel')+BTN(660,380,100,34,'Clone','blue',14)+T(595,440,'GitHub Desktop',{s:14,c:'#57606a',w:700,a:'middle'})+
  HL(28,84,354,64,'1')+HL(652,372,116,50,'2'))},
newrepo:{t:'创建仓库、上传文件',leg:['右上角 + → New repository','起名字（英文）','选 Public 公开 / Private 私有','点 Create repository 创建','进仓库后 Add file → Upload files，把文件拖进去'],
svg:()=>win('github.com/new',
  hdr()+BTN(696,12,48,26,'+ ▾')+R(560,44,184,64,'#fff','#d0d7de',8,'filter="drop-shadow(0 6px 14px rgba(0,0,0,.12))"')+R(566,50,172,26,'#ddf4ff','none',4)+T(578,68,'New repository',{s:13,w:700})+T(578,98,'Import repository',{s:13,c:'#57606a'})+
  T(24,92,'Create a new repository',{s:20,w:700})+L(24,106,500,106)+
  T(24,134,'Owner',{s:13,w:600})+BTN(24,142,120,28,'localsend ▾')+T(156,162,'/',{s:16,c:'#57606a'})+T(172,134,'Repository name *',{s:13,w:600})+R(172,142,240,28)+T(182,161,'my-first-repo',{s:13})+
  T(24,200,'Description (optional)',{s:13,w:600})+R(24,208,388,28)+
  C(36,268,7,'#0969da')+C(36,268,3,'#fff')+T(52,273,'Public',{s:14,w:700})+T(52,292,'Anyone can see this repository',{s:11,c:'#57606a'})+
  `<circle cx="36" cy="320" r="7" fill="#fff" stroke="#8c959f"/>`+T(52,325,'Private',{s:14,w:700})+T(52,344,'Only you can see this repository',{s:11,c:'#57606a'})+
  R(24,364,14,14,'#0969da','none',3)+T(46,376,'Add a README file',{s:13})+BTN(24,396,170,34,'Create repository','green',14)+
  R(520,190,256,240,'#f3f6fc','#c9d3e6',10)+T(536,216,'创建好之后：',{s:13,w:700,c:'#2f6bff'})+BTN(640,230,120,28,'Add file ▾')+R(600,264,160,70,'#fff','#d0d7de',8)+T(612,290,'Create new file',{s:13,c:'#57606a'})+R(606,302,148,26,'#ddf4ff','none',4)+T(618,320,'Upload files',{s:13,w:700})+
  R(540,348,216,66,'#fff','#8c959f',8,'stroke-dasharray="6 5"')+T(648,386,'把文件拖到这里',{s:13,c:'#57606a',a:'middle'})+
  HL(560,44,184,36,'1')+HL(166,124,252,52,'2')+HL(18,252,330,102,'3')+HL(18,390,182,46,'4')+HL(596,298,166,36,'5'))}
};


Object.keys(F).forEach(k=>{window.FIGS[k]=F[k].svg;});
const st=document.createElement('style');
st.setAttribute('data-b1','boxes-wrap');
st.textContent='.bx .rc{white-space:normal;overflow:visible;line-height:1.25;overflow-wrap:break-word;word-break:break-word}';
document.documentElement.appendChild(st);
})();
