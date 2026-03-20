// utils/types.ts
export interface LangContent {
  title?: string | null;
  tags: string[];
}

export interface ImageProps {
  id: number;
  src: string;
  width: number;
  height: number;

  blurDataUrl?: string;
  folderName?: string;

  difficulty?: number;
  computer?: number;

  author?: string | null;
  date?: string | null;

  // 🇫🇷 / 🇬🇧 multilingual content
  fr: LangContent;
  en: LangContent;
}
