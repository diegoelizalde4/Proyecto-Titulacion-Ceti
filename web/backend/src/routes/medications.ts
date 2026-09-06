import { Router } from "express";
import { store } from "../store/index.js";
import { requireAuth } from "../middleware/auth.js";

export const medicationsRouter = Router();

medicationsRouter.get("/medications", requireAuth, async (req, res) => {
  const search = String(req.query.search ?? "").toLowerCase();
  let list = await store.medications();
  if (search) {
    list = list.filter((m) =>
      m.name.toLowerCase().includes(search) || m.key.includes(search));
  }
  res.json(list);
});
