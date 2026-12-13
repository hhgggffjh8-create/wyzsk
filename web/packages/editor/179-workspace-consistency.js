// RC104: optimistic snapshot checks for asynchronous or cross-window workbench actions.
function ks104WorkspaceBase(current){return JSON.stringify(rc15Compile(current))}
function ks104WorkspaceAssert(expected,live=true){if(!live||!rc15Session||ks104WorkspaceBase(rc15Session)!==expected)throw Error('工作台已改变或窗口已关闭，请重新打开');return true}

