let pending=null,loaded=false;
export function loadPortableIO(){if(!pending){pending=import('./portable-io.mjs').then(m=>{loaded=true;return m},e=>{pending=null;throw e})}return pending}
export function portableIOStatus(){return loaded?'ready':pending?'loading':'idle'}
