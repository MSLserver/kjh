const $ = id => document.getElementById(id);
async function loadConfig(){
  const r=await fetch('/api/config'); const c=await r.json();
  $('wallet').value=c.wallet||''; $('pool').value=c.pool||'';
  $('worker').value=c.worker||'worker01'; $('threads').value=c.threads||4;
}
async function loadReleases(){
  try{
    const r=await fetch('/api/releases'); const data=await r.json();
    if(!r.ok) throw new Error(data.error||'获取版本失败');
    $('version').textContent='最新版本：'+data.version;
    $('releasePage').href=data.page;
    const box=$('downloads'); box.textContent='';
    if(!data.assets.length){box.textContent='该版本暂未发现可下载压缩包。';return;}
    data.assets.forEach(a=>{
      const row=document.createElement('div'); row.className='download';
      const name=document.createElement('strong'); name.textContent=a.name;
      const link=document.createElement('a'); link.href=a.url; link.textContent='从 GitHub 下载 ↗';
      link.target='_blank'; link.rel='noopener noreferrer';
      row.append(name,link); box.append(row);
    });
  }catch(e){$('releaseError').textContent=e.message;$('downloads').textContent='暂时无法加载下载列表。请稍后重试或访问官方发布页。';}
}
$('configForm').addEventListener('submit',async e=>{
  e.preventDefault(); $('saveMessage').textContent='正在保存…';
  const body={wallet:$('wallet').value,pool:$('pool').value,worker:$('worker').value,threads:Number($('threads').value)};
  try{
    const r=await fetch('/api/config',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const data=await r.json(); if(!r.ok) throw new Error(data.error||'保存失败');
    $('saveMessage').textContent='配置已保存。';
  }catch(err){$('saveMessage').textContent=err.message;}
});
loadConfig(); loadReleases();
