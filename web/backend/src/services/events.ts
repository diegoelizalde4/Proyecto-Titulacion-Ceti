// Avisos en tiempo real hacia la web (Server-Sent Events).
//
// La campana y la cola del panel se consultaban cada 30 s. Una alerta de riesgo
// alto no puede esperar ese intervalo: la web del médico abre GET /api/events y
// deja la conexión abierta; cuando el servidor registra una notificación para
// ese usuario, le escribe un evento y la web actúa al instante.
//
// Las conexiones viven en memoria: vale mientras el backend corra en una sola
// réplica, como el contador de intentos (services/attempts.ts). Con más réplicas
// haría falta un canal compartido (Redis, PostgreSQL LISTEN/NOTIFY).
import type { Response } from "express";

const clients = new Map<string, Set<Response>>();

export function subscribe(userId: string, res: Response): () => void {
  let set = clients.get(userId);
  if (!set) clients.set(userId, (set = new Set()));
  set.add(res);
  return () => {
    set!.delete(res);
    if (set!.size === 0) clients.delete(userId);
  };
}

/** Escribe un evento a todas las pestañas abiertas de esos usuarios. */
export function publish(userIds: string[], event: string, data: unknown): void {
  const frame = `event: ${event}\ndata: ${JSON.stringify(data)}\n\n`;
  for (const id of new Set(userIds)) {
    for (const res of clients.get(id) ?? []) {
      try {
        res.write(frame);
      } catch {
        /* conexión cerrada: la limpia su propio manejador de "close" */
      }
    }
  }
}

/** Conexiones abiertas de un usuario (para las pruebas y el diagnóstico). */
export const connectionsOf = (userId: string) => clients.get(userId)?.size ?? 0;
