// M31: optimistic project transaction; explicit validation, revision and fault ports.
export function createProjectTransactions({read,write,persist,validate,notify=()=>{},onFault=()=>{}}){
 let revision=0,committing=false;
 function begin(){
  if(committing)throw Error('工程事务提交中');
  let base=JSON.stringify(read()),draft=JSON.parse(base),closed=false;const expected=revision;
  return Object.freeze({draft,commit(){
   if(closed)throw Error('事务已结束');closed=true;
   if(committing){base=null;throw Error('工程事务提交中')}
   committing=true;
   try{
    if(revision!==expected||JSON.stringify(read())!==base)throw Error('工程事务过期');
    const issues=validate(draft);if(issues.length)throw Error('工程一致性校验失败：'+issues[0]);
    if(JSON.stringify(draft)===base)return revision;
    const candidate=structuredClone(draft),old=read();
    write(candidate);try{persist()}catch(e){write(old);throw e}
    const next=++revision;
    try{notify(next)}catch(e){try{onFault(e)}catch{}}
    return next;
   }finally{base=null;committing=false}
  },abort(){closed=true;base=null}})
 }
 return Object.freeze({begin,revision:()=>revision,inspect:()=>validate(read())})
}
