import { useEffect, useRef } from 'react'
import Plotly from 'plotly.js-dist-min'
import type { Frame } from '../services/bridge'
import { divergingScale } from './colorscale'

export function VorticityPlot({ frame, zmin, zmax }: { frame: Frame; zmin?: number; zmax?: number }) {
  const element = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!element.current) return
    const bound = Math.max(...frame.z.flat().map(Math.abs)) || 1
    void Plotly.react(element.current, [{ type: 'heatmap', x: frame.x, y: frame.y, z: frame.z,
      colorscale: divergingScale, zmin: zmin ?? -bound, zmax: zmax ?? bound,
      colorbar: { title: { text: frame.field } }, hovertemplate: 'x=%{x:.3f}<br>y=%{y:.3f}<br>valor=%{z:.5f}<extra></extra>' }],
    { paper_bgcolor: '#1b2533', plot_bgcolor: '#1b2533', font: { color: '#e5e7eb' },
      margin: { l: 50, r: 25, t: 20, b: 45 }, xaxis: { title: { text: 'x' } },
      yaxis: { title: { text: 'y' }, scaleanchor: 'x', scaleratio: 1 }, autosize: true },
    { responsive: true, displaylogo: false })
    return () => { if (element.current) Plotly.purge(element.current) }
  }, [frame, zmin, zmax])
  return <div ref={element} className="vorticity-plot" role="img"
              aria-label={`${frame.field} no passo ${frame.step}, tempo ${frame.time}`} />
}
