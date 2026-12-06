// Explicit synchronous presentation effect boundary. Call order is retained; same-channel reentry is a fault.
export function createRenderEffects(){let ports=null;const active=new Set(),counts=new Map();let rejected=0;
 function bind(next){if(ports)throw Error('Render effects already bound');const names=['all','header','center','props','timeline','resources'];if(names.some(n=>typeof next[n]!=='function'))throw Error('Missing render port');ports=Object.freeze({...next})}
 function refresh(...channels){if(!ports)throw Error('Render effects not bound');for(const channel of channels){if(!Object.hasOwn(ports,channel))throw Error('Unknown render channel '+channel);if(active.has(channel)){rejected++;throw Error('Reentrant render effect '+channel)}active.add(channel);counts.set(channel,(counts.get(channel)||0)+1);try{ports[channel]()}finally{active.delete(channel)}}}
 return Object.freeze({bind,refresh,inspect:()=>({active:[...active],counts:Object.fromEntries(counts),rejected})})
}
