 async function refresh(){
  try{
    const r=await fetch('/api/status'); const d=await r.json();
    document.getElementById('state').textContent='Работает';
    document.getElementById('serverTime').textContent='Время сервера: '+new Date(d.server_time).toLocaleString('ru-RU');
    const log=document.getElementById('log');
    log.innerHTML=d.events.length?d.events.map(e=>`<div><b>${e.label}</b><br>${e.time}<br>${e.detail}</div>`).join(''):'Пока нет выполненных проверок.';
  }catch(e){document.getElementById('state').textContent='Недоступен';}
}
document.getElementById('test').addEventListener('click',async()=>{
  const b=document.getElementById('test');b.disabled=true;b.textContent='Проверяем…';
  try{await fetch('/api/test-check',{method:'POST'});await refresh();b.textContent='Готово';}
  catch(e){b.textContent='Ошибка соединения';}
  setTimeout(()=>{b.disabled=false;b.textContent='Проверить сейчас'},1800);
});
refresh();setInterval(refresh,30000);
