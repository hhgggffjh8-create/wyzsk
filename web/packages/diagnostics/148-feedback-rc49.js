// RC49: deterministic operation planner, pure fault detection, no random destructive UI clicks.
function rc49Plan(seed,count){if(!Number.isInteger(seed)||!Number.isInteger(count)||count<1||count>10000)throw Error('随机计划参数无效');let s=seed>>>0;return Array.from({length:count},()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return Object.keys(rc43Steps)[s>>>30]})}
function rc49Inspect(){let a=rc43Snapshot(),issues=[];if(a.dialogs>1||a.covers>1)issues.push('重复弹窗或遮罩');if(!a.dialog&&a.covers)issues.push('孤立遮罩');if(a.stepCount>1)issues.push('多个学习步骤选中');if(a.items.图片&&a.items.模型)issues.push('图片和模型同时存在');if(a.items.设计输入&&a.mounted.运行组件)issues.push('设计模式残留运行组件');if(a.items.注释编辑&&!a.items.展开注释)issues.push('注释属性残留');return issues}

// Historical version-only launcher wrapper consolidated in 157-final-reliability.js.
