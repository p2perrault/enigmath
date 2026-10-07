// utils/cachedImages.ts
import fs from "fs";
import path from "path";
import type { ImageProps } from "./types";
import publishedEnigmas from "../tools/published-enigmas.json";

let cachedResults: ImageProps[] | null = null;

type LangBlock = {
  title?: string;
  date?: string;
  tags: string[];
};

export default async function getResults(): Promise<ImageProps[]> {
  if (cachedResults) return cachedResults;

  const enigmasDir = path.join(process.cwd(), "public", "enigmas");
  if (!fs.existsSync(enigmasDir)) return [];

  const folderNames = publishedEnigmas
    .filter((e) => e.date.trim() !== "")
    .map((e) => e.folder)
    .filter((folder) =>
      fs.existsSync(path.join(enigmasDir, folder))
    );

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
        date: parts[4],
        tags: parts.slice(5),
      };
    } catch (err) {
      console.error(`Cannot read ${filePath}`, err);
      return { tags: [] };
    }
  }

  cachedResults = folderNames.map((folder, idx) => {
    const folderPath = path.join(enigmasDir, folder);

    // ---------------- IMAGE ----------------
    const imageFile = "image.png";

    if (!imageFile) {
      console.warn(`No image found in folder "${folder}"`);
    }

    const src = imageFile
      ? `/enigmas/${encodeURIComponent(folder)}/${encodeURIComponent(imageFile)}`
      : "";

    // ---------------- SHARED METADATA (difficulty/computer/author still global) ----------------
    const tagsFile = path.join(folderPath, "fr", "tags.txt");

    let computer = 0;
    let difficulty = 0;
    let author: string | undefined;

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
      } catch (err) {
        console.error(`Cannot read tags.txt in "${folder}"`, err);
      }
    }

    // ---------------- MULTILINGUAL DATA (title, date, tags — per language) ----------------
    const fr: LangBlock = parseLang(path.join(folderPath, "fr", "tags.txt"));
    const en: LangBlock = parseLang(path.join(folderPath, "en", "tags.txt"));

    return {
      id: idx + 1,
      folderName: folder,
      src,
      width: 640,
      height: 360,

      difficulty,
      computer,
      author,

      fr,
      en,
    };
  });

  return cachedResults;
}