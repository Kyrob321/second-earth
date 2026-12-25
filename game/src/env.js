// what kind of device this is. ?touch=1 or 0 and ?q=low or high override it.
const q=new URLSearchParams(location.search),t=q.get('touch'),g=q.get('q');
export const TOUCH=t?t==='1':navigator.maxTouchPoints>0&&matchMedia('(pointer:coarse)').matches;
export const LOW=g?g==='low':TOUCH; // lighter graphics for phones and tablets
export const tall=()=>TOUCH&&innerHeight>innerWidth;
if(TOUCH)document.body.classList.add('touch');
