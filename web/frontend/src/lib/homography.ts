// Homografía entre el recuadro unitario de la cuadrícula (u, v en 0..1) y sus
// cuatro esquinas en la foto. Con ella las divisiones de filas y columnas se
// dibujan rectas sobre una foto tomada en perspectiva, y un punto del mouse se
// traduce a «qué fracción de la cuadrícula es», que es lo que recibe la IA.
export type Pt = [number, number];

/** Resuelve A·x = b (8×8) por eliminación gaussiana con pivoteo parcial. */
function solve(A: number[][], b: number[]): number[] {
  const n = b.length;
  const M = A.map((row, i) => [...row, b[i]]);
  for (let c = 0; c < n; c++) {
    let p = c;
    for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    [M[c], M[p]] = [M[p], M[c]];
    if (Math.abs(M[c][c]) < 1e-12) throw new Error("Esquinas degeneradas");
    for (let r = c + 1; r < n; r++) {
      const f = M[r][c] / M[c][c];
      for (let k = c; k <= n; k++) M[r][k] -= f * M[c][k];
    }
  }
  const x = new Array(n).fill(0);
  for (let r = n - 1; r >= 0; r--) {
    let s = M[r][n];
    for (let k = r + 1; k < n; k++) s -= M[r][k] * x[k];
    x[r] = s / M[r][r];
  }
  return x;
}

/** Matriz 3×3 (por filas) que lleva src[i] a dst[i]. */
export function homography(src: Pt[], dst: Pt[]): number[] {
  const A: number[][] = [];
  const b: number[] = [];
  for (let i = 0; i < 4; i++) {
    const [x, y] = src[i];
    const [u, v] = dst[i];
    A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u);
    A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v);
  }
  return [...solve(A, b), 1];
}

export function apply(H: number[], [x, y]: Pt): Pt {
  const w = H[6] * x + H[7] * y + H[8];
  return [(H[0] * x + H[1] * y + H[2]) / w, (H[3] * x + H[4] * y + H[5]) / w];
}

const UNIT: Pt[] = [[0, 0], [1, 0], [1, 1], [0, 1]];

/** Recuadro unitario → foto, y su inversa. */
export function gridMaps(quad: Pt[]) {
  return { toPhoto: homography(UNIT, quad), toGrid: homography(quad, UNIT) };
}
