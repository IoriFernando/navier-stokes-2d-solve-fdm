import { useEffect, useRef } from 'react'
import Plotly from 'plotly.js-dist-min'
import type { Frame } from '../services/bridge'
import { divergingScale } from './colorscale'

/** Miniatura estática de um campo real, com escala simétrica em torno de zero. */
export function FieldThumbnail({ frame, label }: { frame: Frame; label: string }) {
  const element = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!element.current) return
    const bound = Math.max(...frame.z.flat().map(Math.abs)) || 1
    void Plotly.react(element.current, [{ type: 'heatmap', x: frame.x, y: frame.y, z: frame.z,
      colorscale: divergingScale, zmin: -bound, zmax: bound, zsmooth: 'best',
      showscale: false, hoverinfo: 'skip' }],
    { paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)', margin: { l: 0, r: 0, t: 0, b: 0 },
      xaxis: { visible: false }, yaxis: { visible: false, scaleanchor: 'x', scaleratio: 1 }, autosize: true },
    { staticPlot: true, responsive: true, displayModeBar: false })
    return () => { if (element.current) Plotly.purge(element.current) }
  }, [frame])
  return <div ref={element} className="field-thumbnail" role="img" aria-label={label} />
}
