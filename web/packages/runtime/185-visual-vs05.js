// VS05: ordinary modal focus ownership. Specialist docks retain their own focus policy.
let ksv5Current=null,ksv5Serial=0;
function ksv5Focusable(box){return [...box.querySelectorAll('button,input,select,textarea,a[href],summary,[tabindex],[contenteditable=true]')].filter(e=>!e.disabled&&e.tabIndex>=0&&!e.closest('[inert],[hidden]')&&e.getClientRects().length&&getComputedStyle(e).visibility==='visible');}
function ksv5Attach(cover,box,opener){
 const prior=ksv5Current;const origin=prior?.box.contains(opener)?prior.opener:opener;
 const token=++ksv5Serial;
 // The existing lifecycle observer handles real removal; do not create another observer.
 queueMicrotask(()=>{if(token!==ksv5Serial||!cover.isConnected)return;
 if(!box.classList.contains('u42ordinary')||box.classList.contains('u50workbench')||cover.classList.contains('ws23cover'))return;
 const record={cover,box,opener:origin,token};ksv5Current=record;
 box.tabIndex=-1;const heading=box.querySelector(':scope > h2');if(heading){heading.id='ksv-dialog-'+token;box.setAttribute('aria-labelledby',heading.id)}
 const owner=rc54Owner(cover);owner.own('visual-focus',()=>{if(ksv5Current!==record)return;ksv5Current=null;if(document.querySelector('#overlay .modalcover'))return;let target=record.opener;if(!target?.isConnected||target.closest('[inert],[hidden]')||!target.getClientRects().length)target=document.querySelector('#header .u76launcher')||document.querySelector('#header button');target?.focus({preventScroll:true})});
 owner.listen(box,'keydown',e=>{if(e.key!=='Tab'||ksv5Current!==record)return;const list=ksv5Focusable(box),first=list[0],last=list.at(-1);if(!first){e.preventDefault();box.focus();return}if(e.shiftKey&&(document.activeElement===first||document.activeElement===box)){e.preventDefault();last.focus()}else if(!e.shiftKey&&(document.activeElement===last||document.activeElement===box)){e.preventDefault();first.focus()}});
 if(!box.contains(document.activeElement))box.focus({preventScroll:true});
 ksv6Enter(cover,box);
 });
}
