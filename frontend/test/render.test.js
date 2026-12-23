import { expect, test } from "../../websocket-server/node_modules/vitest/dist/index.js";
import { esc, kartu } from "../public/render.js";

test("teks berbahaya di-escape", () => expect(esc("<script>")).not.toContain("<"));
test("daftar kosong punya pesan", () => expect(kartu([])).toContain("Belum ada"));
