// utils/types.ts
export interface LangContent {
  title?: string | null;
  date?: string;
  tags: string[];
}

/** Scores of a single question of an enigma (one line "difficulty computer" in tags.txt). */
export interface QuestionScore {
  difficulty: number | null;
  computer: number | null;
}

export interface ImageProps {
  id: number;
  src: string;
  width: number;
  height: number;

  blurDataUrl?: string;
  folderName?: string;

  // One entry per question, in order (question 1 first).
  questions: QuestionScore[];

  author?: string | null;

  // 🇫🇷 / 🇬🇧 multilingual content
  fr: LangContent;
  en: LangContent;
}