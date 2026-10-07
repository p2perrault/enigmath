// utils/cachedImages.ts
import fs from "fs";
import path from "path";
import type { ImageProps, QuestionMeta } from "./types";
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

  // ---------------- PER-QUESTION RATINGS ----------------
  // File: public/enigmas/<folder>/questions.txt
  // One line per question, in the order of the questions in text.md:
  //
  //   <difficulty> <computer>
  //
  // Values are separated by spaces or ";". Use "-" for "not rated".
  // Decimal comma ("2,5") and decimal point ("2.5") are both accepted.
  // Empty lines and lines starting with "#" are ignored.
  function parseQuestions(filePath: string): QuestionMeta[] {
    if (!fs.existsSync(filePath)) return [];

    const toNumber = (s?: string): number | null => {
      if (s === undefined || s === "" || s === "-") return null;
      const n = Number(s.replace(",", "."));
      return Number.isNaN(n) ? null : n;
    };

    try {
      const lines = fs
        .readFileSync(filePath, "utf8")
        .split(/\r?\n/)
        .map((l) => l.trim())
        .filter((l) => l !== "" && !l.startsWith("#"));

      return lines.map((line, i) => {
        const [difficulty, computer] = line.split(/[\s;]+/);
        return {
          number: i + 1,
          difficulty: toNumber(difficulty),
          computer: toNumber(computer),
        };
      });
    } catch (err) {
      console.error(`Cannot read ${filePath}`, err);
      return [];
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

    // ---------------- SHARED METADATA (author is still global) ----------------
    const tagsFile = path.join(folderPath, "fr", "tags.txt");

    let author: string | undefined;

    if (fs.existsSync(tagsFile)) {
      try {
        const raw = fs.readFileSync(tagsFile, "utf8");

        const parts = raw
          .split(/\r?\n/)
          .map((t) => t.trim())
          .filter(Boolean);

        author = parts[3];
      } catch (err) {
        console.error(`Cannot read tags.txt in "${folder}"`, err);
      }
    }

    // ---------------- MULTILINGUAL DATA (title, date, tags — per language) ----------------
    const fr: LangBlock = parseLang(path.join(folderPath, "fr", "tags.txt"));
    const en: LangBlock = parseLang(path.join(folderPath, "en", "tags.txt"));

    // ---------------- PER-QUESTION RATINGS ----------------
    const questions = parseQuestions(path.join(folderPath, "questions.txt"));

    return {
      id: idx + 1,
      folderName: folder,
      src,
      width: 640,
      height: 360,

      author,
      questions,

      fr,
      en,
    };
  });

  return cachedResults;
}