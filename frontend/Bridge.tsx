export default function Bridge(){
  return <svg viewBox="0 0 510 220" className="scene" aria-hidden="true">
    <defs>
      <linearGradient id="sea" x2="0" y2="1"><stop stopColor="#88d7ce"/><stop offset="1" stopColor="#cff3e6"/></linearGradient>
      <g id="pine"><path fill="#16585a" d="M0 0l-9 22h5l-9 17h8l-11 20h32L5 39h8L4 22h5Z"/><path stroke="#194b51" strokeWidth="3" d="M0 55v10"/></g>
    </defs>
    <circle cx="345" cy="95" r="64" fill="#ffb76c"/>
    <path fill="#fff" opacity=".81" d="M70 52h128q-1-9-30-10q-19-25-44-2Q78 39 70 52M350 71h143q-7-11-35-10q-16-28-52-6q-42-2-56 16"/>
    <path fill="#addfd3" d="M70 157L216 70l63 43 87-31 61 34 83-53v112H70"/>
    <path fill="#74bdb4" d="M90 170l94-55 50 10 66-30 60 34 150-34v80Z"/>
    <path fill="#499997" d="M0 180l174-47 79 25 68-30 66 10 123-50v97Z"/>
    <path fill="url(#sea)" d="M0 165h510v55H0z"/>
    <path stroke="#fff" strokeWidth="2" d="M210 189h70m60-12h67m-97 22h79m-142 8h42"/>
    <g stroke="#134957" fill="none">
      <path strokeWidth="6" d="M84 135h410M193 167V47m211 120V47"/>
      <path strokeWidth="2.6" d="M67 130Q148 123 193 53Q299 184 404 53Q451 126 524 128"/>
      {Array.from({length:17},(_,i)=><path key={i} d={'M'+(193+i*13.18)+' '+(53+262*i/16*(1-i/16))+'V135'}/>)}
      <path strokeWidth="2" d="M184 51h18m193 0h18M114 129h374"/>
    </g>
    <path fill="#226965" d="M0 161q73-38 175-16l72 33-74 12 92 30H0M510 125l-74 14-41 40 63 4-87 37h139"/>
    <use href="#pine" x="118" y="82"/><use href="#pine" x="148" y="93"/><use href="#pine" x="452" y="68"/><use href="#pine" x="487" y="32"/>
    <path fill="#133f4a" d="M0 190l97-50 78 40-49 13 85 27H0M510 156l-52 19 31 5-72 40h93"/>
    <path fill="none" stroke="#134957" strokeWidth="2.5" strokeLinecap="round" d="M238 39q7 0 11 6q4-6 11-6m5-14q5 0 8 4q3-4 8-4m-7 32q5 0 8 4q3-4 8-4"/>
  </svg>
}
