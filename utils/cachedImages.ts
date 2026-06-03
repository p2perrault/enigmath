// utils/cachedImages.ts
import fs from "fs";
import path from "path";
import type { ImageProps } from "./types";

let cachedResults: ImageProps[] | null = null;

type LangBlock = {
  title?: string;
  tags: string[];
};

export default async function getResults(): Promise<ImageProps[]> {
  if (cachedResults) return cachedResults;

  const enigmasDir = path.join(process.cwd(), "public", "enigmas");
  if (!fs.existsSync(enigmasDir)) return [];

  const folderNames = fs
    .readdirSync(enigmasDir, { withFileTypes: true })
    .filter((e) => e.isDirectory())
    .map((e) => e.name);

  cachedResults = folderNames.map((folder, idx) => {
    const folderPath = path.join(enigmasDir, folder);

    // ---------------- IMAGE ----------------
    const imageFile = fs.readdirSync(folderPath).find((f) =>
      /\.(jpe?g|png|webp|gif|avif)$/i.test(f)
    );

    if (!imageFile) {
      console.warn(`No image found in folder "${folder}"`);
    }

    const src = imageFile
      ? `/enigmas/${encodeURIComponent(folder)}/${encodeURIComponent(imageFile)}`
      : "";

    // ---------------- SHARED METADATA ----------------
    const tagsFile = path.join(folderPath, "fr", "tags.txt");

    let computer = 0;
    let difficulty = 0;
    let author: string | undefined;
    let date: string | undefined;

    // ---------------- MULTILINGUAL DATA ----------------
    const fr: LangBlock = { tags: [] };
    const en: LangBlock = { tags: [] };

    function parseLang(filePath: string): LangBlock {
      if (!fs.existsSync(filePath)) return { tags: [] };

      try {
        const raw = fs.readFileSync(filePath, "utf8");

        const parts = raw
          .split(/\r?\n/)
          .map((t) => t.trim())
          .filter(Boolean);

        return {
          title: parts[2],
          tags: parts.slice(5),
        };
      } catch (err) {
        console.error(`Cannot read ${filePath}`, err);
        return { tags: [] };
      }
    }

    if (fs.existsSync(tagsFile)) {
      try {
        const raw = fs.readFileSync(tagsFile, "utf8");

        const parts = raw
          .split(/\r?\n/)
          .map((t) => t.trim())
          .filter(Boolean);

        if (!isNaN(Number(parts[0]))) difficulty = Number(parts[0]);
        if (!isNaN(Number(parts[1]))) computer = Number(parts[1]);

        author = parts[3];
        date = parts[4];
      } catch (err) {
        console.error(`Cannot read tags.txt in "${folder}"`, err);
      }
    }

    // load language files
    fr.title = parseLang(path.join(folderPath, "fr", "tags.txt")).title;
    fr.tags = parseLang(path.join(folderPath, "fr", "tags.txt")).tags;

    en.title = parseLang(path.join(folderPath, "en", "tags.txt")).title;
    en.tags = parseLang(path.join(folderPath, "en", "tags.txt")).tags;

    return {
      id: idx + 1,
      folderName: folder,
      src,
      width: 640,
      height: 360,

      difficulty,
      computer,
      author,
      date,

      fr,
      en,
    };
  });

  return cachedResults;
}