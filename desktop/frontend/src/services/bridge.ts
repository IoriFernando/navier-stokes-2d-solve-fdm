export type Config = { n: number; re: number; dt: number; steps: number; stride: number }
export type Field = 'u' | 'v' | 'p' | 'omega'
export type Frame = { field: Field; x: number[]; y: number[]; z: number[][];
  step: number; time: number; orientation: string; units: string }
export type RunStatus = { id: string; status: 'queued' | 'running' | 'completed' | 'failed' | 'cancelled';
  completed_step: number | null; total_steps: number; frames: number[]; progress: number | null; error?: string }
export type Capabilities = { bridge: string; run_case_available: boolean; run_component_available: boolean }
export type ComparisonCase = { id: string; title: string; editable: boolean; n?: number; re?: number;
  dt?: number; steps?: number; frame_steps?: number[] }
export type ComparisonStatus = { id: string; status: RunStatus['status']; case: string;
  config: Config & { case: string; frame_steps: number[] }; python_status: RunStatus['status'];
  fortran_status: RunStatus['status']; python_frames: number[]; fortran_frames: number[];
  aligned_frames: number[]; completed_step: number | null; total_steps: number; error?: string }
export type ComparisonFrame = { case: string; step: number; time: number; field: Field;
  python: Frame; fortran: Frame; difference: Frame; scale: { min: number; max: number };
  max_abs: number; relative: number; tolerance: number; tolerance_source: string;
  within_tolerance: boolean; pressure_reference: string | null }
export type StoredRun = { id: string; type: 'single' | 'comparison'; case: string;
  status: RunStatus['status']; config: { n: number; re: number; dt: number; steps: number; [key: string]: unknown };
  solvers: string[]; frames: number[]; created_at: string | null; ended_at: string | null; error: string | null }
export type HistoryFrame = { type: 'single'; frame: Frame } | { type: 'comparison'; comparison: ComparisonFrame }
export type ValidationMetric = { id: string; label: string; value: unknown; unit: string; source: string; path: string }
export type ValidationArtifact = { path: string; exists: boolean; bytes: number | null; kind: string; image_data?: string }
export type Validation = { id: string; category: string; title: string; objective: string; method: string;
  parameters: Record<string, unknown>; criteria: string[]; metrics: ValidationMetric[]; artifacts: ValidationArtifact[];
  limitations: string; status: 'verified' | 'not_verified'; source: string; source_exists: boolean;
  reproduction_config: string | null; source_data_available: boolean }
export type About = { title: string; institution: string | null; authors: string[]; advisor: string | null;
  institution_note: string; method: string[]; reference: string; academic_sources: string[];
  versions: Record<string, string | null>; environment: Record<string, string>; integrity: {
    run_component: boolean; run_case: boolean; validation_manifest: boolean; verified_validations: number;
    validation_total: number; audit_artifact: boolean; audit_approved: boolean | null; provenance: Record<string, unknown> };
  limitations: string[] }
export type HomeCase = { id: string; target: 'live' | 'compare'; title: string; facts: string[];
  source: string; frame: Frame | null; animation: string | null }
export type Bridge = {
  get_capabilities(): Promise<Capabilities>
  preview_initial(config: Config): Promise<Frame>
  start_simulation(config: Config): Promise<{ id: string; status: string }>
  get_run_status(id: string): Promise<RunStatus>
  get_frame(id: string, step: number): Promise<Frame>
  cancel_simulation(id: string): Promise<RunStatus>
  get_comparison_cases(): Promise<ComparisonCase[]>
  start_comparison(config: Config & { case: string } | { case: string }): Promise<{ id: string; status: string; config: ComparisonStatus['config'] }>
  get_comparison_status(id: string): Promise<ComparisonStatus>
  get_comparison_frame(id: string, step: number, field: Field): Promise<ComparisonFrame>
  cancel_comparison(id: string): Promise<ComparisonStatus>
  list_history(): Promise<StoredRun[]>
  get_run(id: string): Promise<StoredRun>
  get_history_frame(id: string, step: number, field: Field): Promise<HistoryFrame>
  export_run(id: string): Promise<{ path: string; files: number; bytes: number }>
  delete_run(id: string, confirmed: boolean): Promise<{ id: string; deleted: boolean }>
  list_validations(): Promise<Validation[]>
  get_validation(id: string): Promise<Validation>
  export_validation(id: string): Promise<{ path: string; files: number; bytes: number }>
  get_about(): Promise<About>
  get_home_cases(): Promise<HomeCase[]>
  set_fullscreen(enabled: boolean): Promise<{ fullscreen: boolean }>
}

declare global { interface Window { pywebview?: { api: Bridge } } }

/** Executa `load` quando os métodos da ponte existem. O pywebview cria `window.pywebview`
 *  com `api` vazio e só depois injeta os métodos e dispara `pywebviewready`; chamar antes
 *  lançava TypeError no efeito e o React desmontava a árvore (falha intermitente de abertura). */
export function onBridgeReady(load: () => void): () => void {
  if (typeof window.pywebview?.api?.get_capabilities === 'function') {
    load()
    return () => {}
  }
  window.addEventListener('pywebviewready', load, { once: true })
  return () => window.removeEventListener('pywebviewready', load)
}
