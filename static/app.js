const $=id=>document.getElementById(id)
function el(parent,tag,text='',cls=''){
 const e=document.createElement(tag);e.textContent=text;e.className=cls;parent.append(e);return e
}
function button(parent,title,fn,cls=''){
 const b=el(parent,'button',title,cls);b.type='button';b.onclick=fn;return b
}
const names={brand:'العلامة',product:'المنتج أو الخدمة والحقائق',audience:'الجمهور',objective:'الهدف',tone:'النبرة',language:'اللغات',platform:'المنصة',constraints:'القيود'}
const titles={caption:'المنشور',description:'الوصف',headline1:'العنوان الأول',headline2:'العنوان الثاني',cta:'دعوة للإجراء'}
let state,busy=false
function fill(b){
 $('brief').replaceChildren()
 for(const [k,label] of Object.entries(names)){
 const opts=k==='platform'?['Instagram','LinkedIn']:k==='language'?['AR+EN']:null
 const f=el(el($('brief'),'label',label),opts?'select':'textarea')
 if(opts)opts.forEach(o=>el(f,'option',o))
 f.name=k;f.value=b[k];f.dir='auto';f.maxLength=600
 }
}
async function load(id){
 state=await (await fetch('/state')).json()
 $('history').replaceChildren()
 for(const r of state.versions)button($('history'),r.body.brief.brand+' · v'+r.v+(r.approved?' ✓':''),()=>show(r))
 $('calls').textContent=state.calls.map(c=>[c.at,c.campaign.slice(0,8),c.model,c.stage,c.prompt,c.ms+'ms',c.input_tokens+' → '+c.output_tokens,c.status].join('  ')).join('\n')
 show(state.versions.find(r=>r.campaign===id)||state.versions[0])
}
async function post(url,data){
 if(busy)return
 busy=true;$('status').textContent='جارٍ التنفيذ محليًا… قد يستغرق عدة دقائق'
 document.querySelectorAll('button').forEach(b=>b.disabled=true)
 try{
 const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json','X-Studio':document.querySelector('meta[name=token]').content},body:JSON.stringify(data)})
 if(!r.ok)throw Error((await r.json().catch(()=>({}))).error||r.status)
 await load((await r.json()).id);$('status').textContent='تم الحفظ'
 }catch(e){$('status').textContent='تعذّر التنفيذ. تحقق من المدخلات وإذن الصورة وحالة النموذج. '+e.message}
 finally{busy=false;document.querySelectorAll('button').forEach(b=>b.disabled=false)}
}
$('create').onclick=()=>{
 const data={brief:Object.fromEntries(new FormData($('brief'))),permission:$('permission').checked}
 const file=$('file').files[0]
 if(!file)return post('/campaign',data)
 if(!data.permission||file.size>2000000)return alert('يلزم الإذن وصورة لا تتجاوز 2 MB')
 const reader=new FileReader()
 reader.onload=()=>post('/campaign',{...data,image:reader.result.split(',')[1]})
 reader.readAsDataURL(file)
}
function show(r){
 const root=$('work');root.replaceChildren()
 if(!r)return el(root,'h2','اختر علامة تجريبية أو أدخل موجزًا للبدء')
 const {body,campaign,v,approved}=r
 const current=state.versions.find(x=>x.campaign===campaign).v===v
 const act=(a,d={})=>post('/campaign/'+campaign+'/'+a,{version:v,...d})
 el(root,'h2',body.brief.brand+' · '+body.brief.platform+' · v'+v+' · '+(!current?'أرشيف':approved?'معتمد':'مسودة'))
 const info=el(root,'details');el(info,'summary','الموجز والتحليل والمرجع البصري')
 el(info,'h3','حقائق المنتج من الموجز')
 el(info,'p',body.brief.product)
 if(body.asset){
  el(info,'h3','مشاهدات الصورة غير مؤكدة')
  el(info,'p','ظهور القلم في الصورة لا يعني أنه مرفق بالمنتج.')
  el(info,'p',body.asset.observations).dir='auto'
 }
 const {facts,...planning}=body.analysis
 el(info,'pre',JSON.stringify({brief:body.brief,planning,note:body.note},null,2)).dir='ltr'
 const cols=el(root,'div','','cols'),copy=structuredClone(body.copy)
 let dirty=false
 for(const lang of ['ar','en']){
 const box=el(cols,'div','','card');box.dir=lang==='ar'?'rtl':'ltr'
 el(box,'h3',lang==='ar'?'العربية':'English')
 for(const [k,t] of [...Object.entries(titles),...Array.from({length:7},(_,i)=>['day'+(i+1),'اليوم '+(i+1)])]){
 const obj=k.startsWith('day')?copy[lang].plan:copy[lang]
 const f=el(el(box,'label',lang==='ar'?t:k),'textarea')
 f.value=obj[k];f.rows=Math.min(8,2+Math.floor(f.value.length/45));f.readOnly=!current
 f.oninput=()=>{dirty=true;obj[k]=f.value;root.querySelectorAll('a').forEach(a=>a.remove())}
 }
 }
 const panel=el(root,'div','','card')
 el(panel,'h3','مراجعة النموذج · تحتاج تحققًا بشريًا')
 const raw=JSON.stringify(copy)
 if(/https?:|www\./i.test(raw))el(panel,'p','تنبيه — راجع أي رابط مقابل الموجز قبل الاعتماد.')
 for(const [lang,c] of Object.entries(copy)){
 if(new Set(Object.values(c.plan)).size<7)el(panel,'p','توجد أيام متطابقة في خطة '+lang)
 if(body.brief.platform==='Instagram'&&!c.caption.includes('#'))el(panel,'p','راجع وسوم Instagram في '+lang)
 }
 for(const [k,t] of Object.entries(body.review))el(panel,'p',k+' — '+t).dir='auto'
 if(!current)return
 button(panel,'حفظ التعديلات ومراجعتها بإصدار جديد',()=>act('edit',{copy}),'primary')
 const note=el(panel,'textarea');note.placeholder='تعليمات المراجعة'
 button(panel,'مراجعة وتوليد نسخة معدلة',()=>dirty?alert('احفظ التعديلات أولًا'):act('revise',{note:note.value}))
 button(panel,'إعادة التوليد',()=>dirty?alert('احفظ التعديلات أولًا'):act('regenerate'))
 if(approved){
 for(const fmt of ['txt','json'])el(panel,'a','تنزيل '+fmt).href='/export/'+campaign+'/'+v+'.'+fmt
 }else{
 el(panel,'h3','المراجعة البشرية')
 const inputs=['دقة الحقائق','ملاءمة الجمهور والهدف','نبرة العلامة','تنسيق المنصة والأيام السبعة','سلامة العربية ومطابقة الإنجليزية','الالتزام بالقيود'].map(t=>{
 const input=el(el(panel,'label',t),'input');input.type='checkbox';return input})
 button(panel,'اعتماد الإصدار',()=>{
 if(dirty||inputs.some(x=>!x.checked))return alert('احفظ التعديلات وأكمل المراجعة')
 if(confirm('تأكيد اعتماد هذا الإصدار للتصدير المحلي؟'))act('approve',{confirm:true,checks:state.checks})
 },'primary')
 }
}
load().then(()=>{fill(state.samples[0]);state.samples.forEach(b=>button($('samples'),b.brand.split('|')[1],()=>fill(b)))})
