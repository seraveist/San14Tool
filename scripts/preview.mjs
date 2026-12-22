import {readFileSync} from 'node:fs';
import {Pathfinder} from '../apps/simcity/docs/js/search.mjs';
import {openWorld} from '../apps/simcity/docs/js/world.mjs';
import {land} from '../apps/simcity/docs/js/map.mjs';

// Draw a real route once during publishing. The launcher needs no map engine.
export function mapPreview(){
  const world=JSON.parse(readFileSync('apps/simcity/docs/data/world.json'));
  const board=openWorld(world);
  const {tiles}=new Pathfinder(board).route(23037,22195,[],world.referenceWalls);
  const point=t=>[240+(t%220-176)*10,87+(Math.floor(t/220)-.5*(t%2)-103)*11.55];
  const paths=new Map();
  for(let x=151;x<=201;x++)for(let y=96;y<=111;y++){
    const t=x+220*y, [u,v]=point(t),color=land[board.data.tiles[t][0]]||'#c1cbb9';
    paths.set(color,(paths.get(color)||'')+'M'+(u-6.67).toFixed(2)+' '+v.toFixed(2)+'l3.335 -5.78h6.67l3.335 5.78 -3.335 5.78h-6.67Z');
  }
  const towns=[[tiles[0],'수춘'],[tiles.at(-1),'광릉']].map(([t,name])=>{
    const [x,y]=point(t);
    return `<g transform="translate(${x} ${y})"><circle r="6" fill="#ac4325" stroke="white" stroke-width="2"/><rect x="-23" y="-35" width="46" height="24" rx="4" fill="#152e49"/><text y="-18" text-anchor="middle" font-size="14" font-weight="700" font-family="sans-serif" fill="white">${name}</text></g>`;
  });
  const line=tiles.map(t=>point(t).map(n=>n.toFixed(2)).join(',')).join(' ');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 144" width="480" height="144">
    <g stroke="#fff" stroke-width=".48" stroke-opacity=".5">${[...paths].map(([fill,d])=>'<path fill="'+fill+'" d="'+d+'"/>').join('')}</g>
    <g fill="none" stroke-linejoin="round"><polyline points="${line}" stroke="#fff" stroke-width="5"/><polyline points="${line}" stroke="#a43c1d" stroke-width="2.8"/></g>${towns.join('')}</svg>`;
}
