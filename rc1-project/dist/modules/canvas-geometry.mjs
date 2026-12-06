// M19: actual original logic, with explicit legacy ports where needed.
export function ux12Bounds(c){const a=(c.rotation||0)*Math.PI/180,w=Math.abs(c.w*Math.cos(a))+Math.abs(c.h*Math.sin(a)),h=Math.abs(c.w*Math.sin(a))+Math.abs(c.h*Math.cos(a));return {x:c.x+(c.w-w)/2,y:c.y+(c.h-h)/2,w,h}}
export function u47Overlap(a,b,gap=8){return a.x<b.x+b.w+gap&&a.x+a.w+gap>b.x&&a.y<b.y+b.h+gap&&a.y+a.h+gap>b.y}
export function u47FindSpot(ports,b,w,h,x,y,occupied){const {clamp}=ports;function u47FindSpot(b,w,h,x,y,occupied){const xx=clamp(x-w/2,0,b.width-w),yy=clamp(y-h/2,0,b.height-h),xs=new Set([xx,0,b.width-w]),ys=new Set([yy,0,b.height-h]);for(const o of occupied){xs.add(clamp(o.x+o.w+12,0,b.width-w));xs.add(clamp(o.x-w-12,0,b.width-w));ys.add(clamp(o.y+o.h+12,0,b.height-h));ys.add(clamp(o.y-h-12,0,b.height-h))}let best=null,dist=Infinity;const xarr=[...xs].sort((a,z)=>Math.abs(a-xx)-Math.abs(z-xx)).slice(0,80),yarr=[...ys].sort((a,z)=>Math.abs(a-yy)-Math.abs(z-yy)).slice(0,80);for(const a of xarr)for(const z of yarr){const d=(a-xx)**2+(z-yy)**2;if(d>=dist)continue;const q={x:a,y:z,w,h};if(!occupied.some(o=>u47Overlap(q,o))){best=q;dist=d}}return best||{x:xx,y:yy,w,h,overlap:true}}
return u47FindSpot(b,w,h,x,y,occupied)}
export function u47Place(ports,b,c,point,occupied){const {u47FindSpot}=ports;function u47Place(b,c,point,occupied){c.w=Math.min(c.w,b.width);c.h=Math.min(c.h,b.height);const q=u47FindSpot(b,c.w,c.h,point.x,point.y,occupied);c.x=q.x;c.y=q.y;b.containers.push(c);occupied.push(ux12Bounds(c));return !!q.overlap}
return u47Place(b,c,point,occupied)}
export function u44Bounds(cs){const a=cs.map(ux12Bounds),x=Math.min(...a.map(q=>q.x)),y=Math.min(...a.map(q=>q.y));return {x,y,w:Math.max(...a.map(q=>q.x+q.w))-x,h:Math.max(...a.map(q=>q.y+q.h))-y}}
export function ux12Point(ports,e){const {$,baseScale}=ports;function ux12Point(e){const r=$('#stage').getBoundingClientRect();return {x:(e.clientX-r.left)/baseScale,y:(e.clientY-r.top)/baseScale}}
return ux12Point(e)}
export function ux12Hit(ports,e){const {board}=ports;function ux12Hit(e){const n=document.elementFromPoint(e.clientX,e.clientY)?.closest('#stage .container');return board()?.containers.find(c=>c.id===n?.dataset.cid&&!c.hidden)}
return ux12Hit(e)}
export function u44Point(ports,e){const {$,baseScale}=ports;function u44Point(e){const r=$('#stage').getBoundingClientRect();return{x:(e.clientX-r.left)/baseScale,y:(e.clientY-r.top)/baseScale}}
return u44Point(e)}
export function u47Point(ports,e){const {$,baseScale,board,clamp}=ports;function u47Point(e){const r=$('#stage').getBoundingClientRect(),b=board();return {x:clamp((e.clientX-r.left)/baseScale,0,b.width),y:clamp((e.clientY-r.top)/baseScale,0,b.height)}}
return u47Point(e)}
