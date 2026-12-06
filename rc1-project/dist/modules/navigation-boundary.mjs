// Navigation policy: validate selection before writing the shared legacy state.
export function createNavigationBoundary(ports){
 function go(target){ports.beforeNavigate();ports.closeMenus();if(ports.isPreview())ports.stopPreview();ports.setRoute(target);ports.render()}
 function enter(id){const pack=ports.findPack(id);if(!pack?.boards?.length){ports.report('知识包不存在或没有画板');return false}ports.selectPack(id,pack.boards[0].id);ports.navigate('editor');return true}
 function switchBoard(id){if(!ports.findBoard(id)){ports.report('画板不存在');return false}ports.beforeSelection();ports.selectBoard(id);ports.renderSelection();return true}
 function selectContainer(id){if(id!=null&&!ports.findContainer(id)){ports.report('容器不存在');return false}ports.selectContainer(id);ports.renderSelection();return true}
 return Object.freeze({go,enter,switchBoard,selectContainer});
}
