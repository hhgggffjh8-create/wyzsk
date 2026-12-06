// Preserve the legacy data-protection fallback; startup failure never triggers a second seed.
export async function runLegacyStartup(p){
 try{
  try{
   p.setDB(await p.openDB());const saved=await p.readDB();
   if(saved?.version===1&&Array.isArray(saved.packages))p.setProject(saved);
   else if(saved)throw Error('存储版本无法读取');else{p.seed();p.save()}
   p.setStartup('工程初始化完成');p.log('startup','storage','ok');
  }catch{p.setReadFailed(!!p.getDB());p.setStartup(p.getDB()?'读取失败 · 保护旧存储':'临时会话 · 无持久化');p.log('startup','storage','fallback');p.seed()}
  p.render();p.observe('启动基线','系统');if(p.getReadFailed())p.toast('旧数据读取失败：已禁止覆盖旧存储，请导出备份');return true;
 }catch{p.setStartup('启动界面或初始化失败');p.safe();p.log('startup','core','fatal');p.fatal();return false}
}
