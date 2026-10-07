// utils/cachedImages.ts
import fs from "fs";
import path from "path";
import type { ImageProps, QuestionScore } from "./types";
import publishedEnigmas from "../tools/published-enigmas.json";

let cachedResults: ImageProps[] | null = null;

type LangBlock = {
  title?: string;
  date?: string;
  tags: string[];
};

type ParsedTagsFile = {
  questions: QuestionScore[];
  author?: string;
  lang: LangBlock;
};

// A score line looks like "1.8 2.5" → difficulty 1.8, computer 2.5
const SCORE_LINE = /^(\d+(?:[.,]\d+)?)\s+(\d+(?:[.,]\d+)?)$/;

const toNumber = (s: string): number | null => {
  const n = Number(s.replace(",", "."));
  return Number.isFinite(n) ? n : null;
};

/**
 * tags.txt format (blank lines are ignored):
 *
 *   <difficulty> <computer>      ← one line per question (1..N)
 *   ...
 *   <title>
 *   <author>
 *   <date>
 *   <tag>
 *   <tag>
 *   ...
 */
function parseTagsFile(filePath: string): ParsedTagsFile {
  if (!fs.existsSync(filePath)) return { questions: [], lang: { tags: [] } };

  try {
    const lines = fs
      .readFileSync(filePath, "utf8")
      .split(/\r?\n/)
      .map((t) => t.trim())
      .filter(Boolean);

    // Leading score lines = one per question
    const questions: QuestionScore[] = [];
    let i = 0;
    while (i < lines.length) {
      const m = lines[i].match(SCORE_LINE);
      if (!m) break;
      questions.push({ difficulty: toNumber(m[1]), computer: toNumber(m[2]) });
      i++;
    }

    const rest = lines.slice(i);

    return {
      questions,
      author: rest[1],
      lang: {
        title: rest[0],
        date: rest[2],
        tags: rest.slice(3),
      },
    };
  } catch (err) {
    console.error(`Cannot read ${filePath}`, err);
    return { questions: [], lang: { tags: [] } };
  }
}

export default async function getResults(): Promise<ImageProps[]> {
  if (cachedResults) return cachedResults;

  const enigmasDir = path.join(process.cwd(), "public", "enigmas");
  if (!fs.existsSync(enigmasDir)) return [];

  const folderNames = publishedEnigmas
    .filter((e) => e.date.trim() !== "")
    .map((e) => e.folder)
    .filter((folder) => fs.existsSync(path.join(enigmasDir, folder)));

  cachedResults = folderNames.map((folder, idx) => {
    const folderPath = path.join(enigmasDir, folder);

    // ---------------- IMAGE ----------------
    const src = `/enigmas/${encodeURIComponent(folder)}/${encodeURIComponent("image.png")}`;

    // ---------------- TAGS FILES ----------------
    // Scores and author are shared between languages → read from the FR file.
    const frParsed = parseTagsFile(path.join(folderPath, "fr", "tags.txt"));
    const enParsed = parseTagsFile(path.join(folderPath, "en", "tags.txt"));

    return {
      id: idx + 1,
      folderName: folder,
      src,
      width: 640,
      height: 360,

      questions: frParsed.questions,
      author: frParsed.author,

      fr: frParsed.lang,
      en: enParsed.lang,
    };
  });

  return cachedResults;
}