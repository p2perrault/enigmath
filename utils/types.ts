// utils/types.ts
export interface LangContent {
  title?: string | null;
  date?: string;
  tags: string[];
}

// Rating of a single question of an enigma
export interface QuestionMeta {
  number: number;            // 1-based, in order of appearance in text.md
  difficulty: number | null; // null = not rated
  computer: number | null;   // null = not rated
}

export interface ImageProps {
  id: number;
  src: string;
  width: number;
  height: number;

  blurDataUrl?: string;
  folderName?: string;

  author?: string | null;

  // Per-question ratings (used by the difficulty / computer range filters)
  questions: QuestionMeta[];

  // 🇫🇷 / 🇬🇧 multilingual content
  fr: LangContent;
  en: LangContent;
}