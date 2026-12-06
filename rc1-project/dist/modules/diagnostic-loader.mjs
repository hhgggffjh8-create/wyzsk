let pending=null,ready=false;
export function loadDiagnostics(){if(!pending)pending=import('./optional-diagnostics.mjs').then(m=>{ready=true;return m},e=>{pending=null;throw e});return pending}
export function diagnosticsStatus(){return ready?'ready':pending?'loading':'idle'}
