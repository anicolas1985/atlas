let layout = 'dominios'
const layoutHelp = {
  dominios: 'Los grupos y colores corresponden a los dominios.',
  semantica: 'La cercanía aproxima la similitud textual. Los colores indican dominios.',
  capas: 'Política, lineamiento, proceso, procedimiento, control, parametría y verificación. El catálogo y el diseño conservan su referencia.',
  radial: 'El primer anillo muestra vecinos directos. El segundo muestra nodos a dos saltos.'
}
const layerNames=['Política','Lineamiento','Proceso','Procedimiento','Control','Parametría','Prueba y evidencia','Catálogo y diseño']
const levels = {
  politica:0, requisito:0, lineamiento:1, criterio:1, proceso:2, procedimiento:3,
  control:4, parametro:5, prueba:6, evidencia_esperada:6,
  domain:7, capability:7, pattern:7, flujo:7, amenaza:7
}
let radialNodes = null
function spiral(node, i, total, height, radius) {
  const angle = i * 2.39996
  const distance = radius * Math.sqrt((i + .5) / total)
  Object.assign(node,{x:distance*Math.cos(angle),y:height,z:distance*Math.sin(angle)})
}
function applyLayout(center) {
  radialNodes = null
  if(layout==='dominios'){
    for(const n of visible)Object.assign(n,n.domainPosition)
  }else if(layout==='semantica'){
    for(const n of visible){
      const [x,y,z]=data.points[n.id]
      Object.assign(n,{x,y,z})
    }
  }else if(layout==='capas'){
    for(let level=0;level<layerNames.length;level++){
      const group=visible.filter(n=>levels[n.type]===level)
      group.forEach((n,i)=>spiral(n,i,group.length,(level-3.5)*87,365))
    }
  }else if(center){
    const available=new Set(visible)
    const neighbors=n=>n.adj.map(([next])=>next).filter(next=>available.has(next))
    const first=[...new Set(neighbors(center))]
    const unique=new Set([center,...first])
    const second=[...new Set(first.flatMap(neighbors))].filter(n=>!unique.has(n))
    radialNodes=new Set([...unique,...second])
    Object.assign(center,{x:0,y:0,z:0})
    for(const [ring,radius] of [[first,185],[second,350]]){
      ring.forEach((n,i)=>{
        const angle=tau*i/ring.length
        Object.assign(n,{x:radius*Math.cos(angle),y:radius*Math.sin(angle),z:radius*.18*Math.sin(angle*3)})
      })
    }
  }
  $('layout-help').textContent=layoutHelp[layout]
  $('bank-example').hidden=layout!=='capas'

}
$('bank-example').onclick=()=>{
  const start=byId.get('BAN-03')
  $('q').value=''
  $('type').value=''
  if(start)choose(start)
}
function isShown(node){
  return !radialNodes||radialNodes.has(node)
}
$('layout').onchange=()=>{
  const center=selected
  layout=$('layout').value
  applyLayout(center)
  zoom=1;panX=panY=0
  if(center)choose(center)
  else draw()
}
