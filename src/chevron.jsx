import React from 'react';
import './chevron.css';
const lines={left:'14 5 7 12 14 19',right:'10 5 17 12 10 19',up:'5 14 12 7 19 14',down:'5 10 12 17 19 10'};
export default function Chevron({direction='down'}){return <svg className="chevron-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><polyline points={lines[direction]||lines.down}/></svg>}
