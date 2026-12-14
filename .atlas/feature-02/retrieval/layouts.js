let layout = 'dominios'
const layoutHelp = {
  dominios: 'Los grupos y colores corresponden a los dominios.',
  semantica: 'La cercanía aproxima la similitud textual. Los colores indican dominios.',
  capas: 'De arriba hacia abajo: gobierno, catálogo, diseño, validación y evidencia.',
  radial: 'El primer anillo muestra vecinos directos. El segundo muestra nodos a dos saltos.'
}
const levels = {
  politica:0, requisito:0, lineamiento:0, criterio:0,
  domain:1, capability:1, pattern:1,
  flujo:2, parametro:2, amenaza:2, prueba:3, evidencia_esperada:4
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
    for(let level=0;level<5;level++){
      const group=visible.filter(n=>levels[n.type]===level)
      group.forEach((n,i)=>spiral(n,i,group.length,(level-2)*120,390))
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
