/** Escala divergente RdBu (ColorBrewer): negativo azul, zero branco, positivo vermelho,
 *  mesma convenção de sinal das figuras do TCC. A "RdBu" embutida no Plotly vai de azul
 *  (mínimo) a vermelho com centro cinza; com reversescale invertia o sinal aparente de ω. */
export const divergingScale: [number, string][] = [
  [0, '#053061'], [0.1, '#2166ac'], [0.2, '#4393c3'], [0.3, '#92c5de'], [0.4, '#d1e5f0'],
  [0.5, '#f7f7f7'], [0.6, '#fddbc7'], [0.7, '#f4a582'], [0.8, '#d6604d'], [0.9, '#b2182b'], [1, '#67001f'],
]
