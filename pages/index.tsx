// pages/index.tsx
import type { NextPage } from "next";
import Head from "next/head";
import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import getBase64ImageUrl from "../utils/generateBlurPlaceholder";
import type { ImageProps, QuestionScore } from "../utils/types";
import { useLastViewedPhoto } from "../utils/useLastViewedPhoto";
import getResults from "../utils/cachedImages";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

interface EnigmaData {
  src: string;
  text: string;
  folderName: string;
  title: string;
  author: string;
  date: string;
}

type Range = [number, number];

// Matches a question line of text.md such as:
//   1. 🌶️${}^{\color{red}1.8}$💻${}^{\color{blue}2.7}$ Quels sont ces deux nombres ?
// and captures difficulty (1.8) and computer (2.7).
const QUESTION_SCORES_LINE =
  /^\s*\d+\.\s*\u{1F336}️?\s*\$\{\}\^\{\\color\{red\}\s*(\d+(?:\.\d+)?)\s*\}\$\s*\u{1F4BB}\s*\$\{\}\^\{\\color\{blue\}\s*(\d+(?:\.\d+)?)\s*\}\$/u;

const SCORE_BOUNDS: Range = [0, 5];
const STEP = 0.1;
const EPS = 1e-9;
const round1 = (n: number) => Math.round(n * 10) / 10;

// ---------------- Dual-thumb range slider ----------------
const thumbClasses =
  "absolute inset-0 w-full h-full m-0 appearance-none bg-transparent pointer-events-none " +
  "[&::-webkit-slider-thumb]:pointer-events-auto [&::-webkit-slider-thumb]:appearance-none " +
  "[&::-webkit-slider-thumb]:w-4 [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:rounded-full " +
  "[&::-webkit-slider-thumb]:border-2 [&::-webkit-slider-thumb]:border-white [&::-webkit-slider-thumb]:shadow " +
  "[&::-webkit-slider-thumb]:bg-gray-700 [&::-webkit-slider-thumb]:cursor-pointer " +
  "[&::-moz-range-thumb]:pointer-events-auto [&::-moz-range-thumb]:appearance-none " +
  "[&::-moz-range-thumb]:w-4 [&::-moz-range-thumb]:h-4 [&::-moz-range-thumb]:rounded-full " +
  "[&::-moz-range-thumb]:border-2 [&::-moz-range-thumb]:border-white [&::-moz-range-thumb]:shadow " +
  "[&::-moz-range-thumb]:bg-gray-700 [&::-moz-range-thumb]:cursor-pointer";

const RangeSlider = ({
  label,
  min,
  max,
  value,
  onChange,
  accent,
}: {
  label: string;
  min: number;
  max: number;
  value: Range;
  onChange: (v: Range) => void;
  accent: string; // tailwind bg class for the selected segment
}) => {
  const [lo, hi] = value;
  const pct = (v: number) => ((v - min) / (max - min)) * 100;

  return (
    <div className="flex items-center gap-3 min-w-[280px] flex-1">
      <span className="text-sm font-semibold whitespace-nowrap w-28">{label}</span>

      <div className="relative h-6 flex-1">
        {/* track */}
        <div className="absolute top-1/2 -translate-y-1/2 h-1 w-full rounded bg-gray-300" />
        {/* selected segment */}
        <div
          className={`absolute top-1/2 -translate-y-1/2 h-1 rounded ${accent}`}
          style={{ left: `${pct(lo)}%`, width: `${pct(hi) - pct(lo)}%` }}
        />
        {/* lower thumb — raised above the upper one when near the right end so it stays grabbable */}
        <input
          type="range"
          min={min}
          max={max}
          step={STEP}
          value={lo}
          aria-label={`${label} min`}
          onChange={(e) => onChange([Math.min(round1(Number(e.target.value)), hi), hi])}
          className={thumbClasses}
          style={{ zIndex: lo > (min + max) / 2 ? 5 : 3 }}
        />
        {/* upper thumb */}
        <input
          type="range"
          min={min}
          max={max}
          step={STEP}
          value={hi}
          aria-label={`${label} max`}
          onChange={(e) => onChange([lo, Math.max(round1(Number(e.target.value)), lo)])}
          className={thumbClasses}
          style={{ zIndex: 4 }}
        />
      </div>

      <span className="text-xs tabular-nums w-20 text-right">
        {lo.toFixed(1)} – {hi.toFixed(1)}
      </span>
    </div>
  );
};

const Home: NextPage<{ images: ImageProps[] }> = ({ images }) => {
  const [lastViewedPhoto, setLastViewedPhoto] = useLastViewedPhoto();
  const lastViewedPhotoRef = useRef<HTMLDivElement>(null);
  const overlayRef = useRef<HTMLDivElement>(null);

  const [activeEnigma, setActiveEnigma] = useState<EnigmaData | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [searchQuery, setSearchQuery] = useState("");

  // Scores range from 0 to 5 for both difficulty and computer.
  const diffBounds: Range = SCORE_BOUNDS;
  const compBounds: Range = SCORE_BOUNDS;

  // null = filter inactive (full range)
  const [diffRange, setDiffRange] = useState<Range | null>(null);
  const [compRange, setCompRange] = useState<Range | null>(null);

  const [toast, setToast] = useState<string | null>(null);
  const [toastVisible, setToastVisible] = useState(false);
  const t = {
    fr: {
      search: "Rechercher...",
      filters: "Filtres",
      difficulty: "Difficulté",
      computer: "Informatique",
      resetFilters: "Réinitialiser",
      downloadSolution: "Télécharger la solution",
      downloadTemplate: "Télécharger le template",
      submitEnigma: "Soumettre une énigme",
      submitEnigma_mail: "Merci d'inclure votre .zip en pièce jointe de ce mail.",
      submitQA: "Soumettre une question/réponse",
      submitQA_mail: "Pour soumettre une question, veuillez suivre la même procédure que pour une nouvelle énigme, en incluant uniquement la question et sa réponse dans le fichier .tex (pas d'énoncé).%0A%0APour soumettre une réponse, ajoutez [X] en préfixe de l’objet du mail, où X correspond au numéro de la question, et suivez la même procédure, en incluant uniquement la réponse dans le fichier .tex (pas d'énoncé et 0 question).%0A%0ADans les deux cas, votre soumission sera évaluée et, si elle est recevable, incorporée à l'énigme actuelle (comme solution alternative dans le cas d’une soumission de réponse).",
      close: "Fermer",
      by: "Par",
      on: "le",
    },
    en: {
      search: "Search...",
      filters: "Filters",
      difficulty: "Difficulty",
      computer: "Computer",
      resetFilters: "Reset",
      downloadSolution: "Download solution",
      downloadTemplate: "Download template",
      submitEnigma: "Submit an enigma",
      submitEnigma_mail: "Please attach your .zip file to this email.",
      submitQA: "Submit a question/answer",
      submitQA_mail: "To submit a question, follow the same procedure as for submitting a new puzzle, but include only the question and its answer in the `.tex` file (no full problem statement). %0A%0ATo submit an answer, prefix the email subject with [X], where X is the question number, and follow the same procedure, including only the answer in the .tex file (no problem statement and no question). %0A%0AIn both cases, your submission will be reviewed and, if accepted, integrated into the existing puzzle (as an alternative solution in the case of an answer submission).",
      close: "Close",
      by: "By",
      on: "on",
    },
  };
  const getLanguageFromURL = (): "fr" | "en" => {
    if (typeof window === "undefined") return "fr";

    const url = new URL(window.location.href);
    const lang = url.searchParams.get("lang");

    return lang === "en" ? "en" : "fr";
  };

  const setLanguageInURL = (lang: "fr" | "en") => {
    const url = new URL(window.location.href);
    url.searchParams.set("lang", lang);
    window.history.replaceState({}, "", url.toString());

    window.dispatchEvent(new Event("popstate"));
  };
  const [, forceUpdate] = useState(0);



  // ---------------- normalize strings ----------------
  const normalize = (str: string) =>
    str
      .toLowerCase()
      .normalize("NFD")                 // separate accents
      .replace(/[\u0300-\u036f]/g, "")  // remove accents
      .replace(/['’"`´]/g, "")          // remove apostrophes
      .replace(/[^a-z0-9\s]/g, " ")     // remove punctuation
      .replace(/\s+/g, " ")             // collapse spaces
      .trim();

  // ---------------- Download solution ----------------
  const triggerDownload = (blob: Blob, filename: string) => {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    link.click();
    URL.revokeObjectURL(link.href);
  };

  const downloadSolution = async () => {
    if (!activeEnigma) return;

    setDownloading(true);
    setProgress(0);

    const folder = activeEnigma.folderName;
    const isIntro = folder === "Introduction";
    const lang = getLanguageFromURL();
    const url = isIntro
      ? `/Introduction/${lang}/template.zip`
      : `/enigmas/${encodeURIComponent(folder)}/${lang}/solution.pdf`;

    const response = await fetch(url);
    if (!response.ok) {
      setDownloading(false);
      setProgress(0);

      setToast(
        lang === "en"
          ? "Available soon"
          : "Prochainement disponible"
      );

      setToastVisible(true);

      // visible 2s puis fade-out
      setTimeout(() => {
        setToastVisible(false);

        // laisse le temps à l'animation de finir
        setTimeout(() => {
          setToast(null);
        }, 300);
      }, 2000);

      return;
    }
    const total = Number(response.headers.get("Content-Length"))  || 0;

    if (!response.body) {
      const blob = await response.blob();
      triggerDownload(blob, isIntro ? "template.zip" : `solution-${lang}.pdf`);
      setDownloading(false);
      return;
    }

    const reader = response.body.getReader();
    let received = 0;
    const chunks: Uint8Array[] = [];

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      chunks.push(value);
      received += value.length;
      if (total > 0) {
        setProgress(Math.round((received / total) * 100));
      }
    }

    const blob = new Blob(chunks as BlobPart[], { type: isIntro ? "application/zip" : "application/pdf" });
    triggerDownload(blob, isIntro ? "template.zip" : `solution-${lang}.pdf`);

    setDownloading(false);
    setProgress(100);
  };

  // ---------------- Load an enigma ----------------
  const loadEnigma = async (
    folderName: string,
    pushHistory = true,
  ) => {
    if (!folderName) return;

    const lang = getLanguageFromURL();
    const isIntro = folderName === "Introduction";

    // Reuse metadata already loaded by getResults() — except for Introduction,
    // which isn't a real enigma and has no entry in `images`.
    const meta = isIntro
      ? null
      : images.find((img) => img.folderName === folderName);

    if (!isIntro && !meta) return;

    try {
      const basePath = isIntro
        ? `/${encodeURIComponent(folderName)}`
        : `/enigmas/${encodeURIComponent(folderName)}`;

      // Only fetch the markdown
      const textResponse = await fetch(`${basePath}/${lang}/text.md`);
      const text = await textResponse.text();

      setActiveEnigma({
        src: meta?.src ?? "",
        text,
        folderName,

        title: isIntro ? "" : meta![lang].title ?? "",
        author: isIntro ? "" : meta!.author ?? "",
        date: isIntro ? "" : meta![lang].date ?? "",
      });

      if (pushHistory) {
        const url = new URL(window.location.href);
        url.hash = encodeURIComponent(folderName);

        window.history.pushState(
          { enigma: folderName },
          "",
          url.toString()
        );
      }
    } catch (err) {
      console.error("Failed to load enigma:", err);
    }
  };

  // ---------------- Open from URL hash + URL language init ----------------
  useEffect(() => {
    const hash = decodeURIComponent(window.location.hash.replace("#", ""));

    if (hash) {
      loadEnigma(hash, false);
    }
  }, []);

  // ---------------- Overlay / body scroll management ----------------
  useEffect(() => {
    if (activeEnigma) {
      document.body.style.overflow = "hidden";
      overlayRef.current?.scrollTo({ top: 0, behavior: "auto" });
    } else {
      document.body.style.overflow = "";
    }
    return () => {
      document.body.style.overflow = "";
    };
  }, [activeEnigma]);

  // ---------------- Back navigation ----------------
  useEffect(() => {
    const handlePopState = () => {
      // force re-render
      forceUpdate((x) => x + 1);

      // reload enigma
      const url = new URL(window.location.href);
      const hash = decodeURIComponent(url.hash.replace("#", ""));

      if (hash) {
        loadEnigma(hash, false);
      } else {
        setActiveEnigma(null);
      }
    };

    window.addEventListener("popstate", handlePopState);
    return () => window.removeEventListener("popstate", handlePopState);
  }, []);

  // ---------------- Scroll to last viewed photo ----------------
  useEffect(() => {
    if (lastViewedPhoto && activeEnigma === null) {
      lastViewedPhotoRef.current?.scrollIntoView({ block: "center" });
      setLastViewedPhoto(null);
    }
  }, [activeEnigma, lastViewedPhoto, setLastViewedPhoto]);

  const closeEnigma = () => {
    setActiveEnigma(null);

    window.history.pushState({}, "", window.location.pathname + window.location.search);
  };

  // ---------------- Filter images ----------------
  const normalizedQuery = normalize(searchQuery);
  const lang = getLanguageFromURL();
  const inRange = (v: number | null, [lo, hi]: Range) =>
    v !== null && v >= lo - EPS && v <= hi + EPS;

  const filtersActive = diffRange !== null || compRange !== null;

  const resetFilters = () => {
    setDiffRange(null);
    setCompRange(null);
  };

  // A question matches when it satisfies every active range.
  const questionMatches = (q: QuestionScore) =>
    (diffRange === null || inRange(q.difficulty, diffRange)) &&
    (compRange === null || inRange(q.computer, compRange));

  // For each question line (1-based) of text.md: true if in range (highlighted),
  // false if out of range (greyed out). Empty when no filter is active.
  const questionLines = new Map<number, boolean>();
  if (activeEnigma && filtersActive) {
    activeEnigma.text.split(/\r?\n/).forEach((line, i) => {
      const m = line.match(QUESTION_SCORES_LINE);
      if (m) {
        questionLines.set(
          i + 1,
          questionMatches({ difficulty: Number(m[1]), computer: Number(m[2]) })
        );
      }
    });
  }

  const filteredImages = images.filter((img) => {
    // ---- difficulty / computer range: at least one question must match ----
    if (filtersActive && !(img.questions ?? []).some(questionMatches)) return false;

    // ---- text search ----
    if (!normalizedQuery) return true;

    const titleMatch =
      img[lang].title && normalize(img[lang].title).includes(normalizedQuery);

    const tagsMatch =
      img[lang].tags?.some((tag) =>
        normalize(tag).includes(normalizedQuery)
      ) ?? false;

    const authorMatch =
      img.author && normalize(img.author).includes(normalizedQuery);

    return titleMatch || tagsMatch || authorMatch;
  });

  return (
    <>
      <Head>
        <title>Enigmath</title>
      </Head>

      <main className="mx-auto max-w-[1960px] p-4">
        {/* ---------------- Header + Search ---------------- */}
        <div className="mb-4 flex items-center gap-3">
          {/* Logo */}
          <div
            onClick={() => loadEnigma("Introduction")}
            className="h-16 aspect-[2/1] relative overflow-hidden rounded cursor-pointer group transition"
          >
            <div className="absolute inset-0 pointer-events-none bg-transparent group-hover:bg-white/25 transition" />
            <div
              className="h-full w-full bg-[rgb(255,255,255)]"
              style={{
                WebkitMaskImage: "url('/Introduction/logo.svg')",
                maskImage: "url('/Introduction/logo.svg')",
                WebkitMaskSize: "contain",
                maskSize: "contain",
                WebkitMaskRepeat: "no-repeat",
                maskRepeat: "no-repeat",
                WebkitMaskPosition: "center",
                maskPosition: "center",
              }}
            />
          </div>

          {/* Search */}
          <input
            type="text"
            placeholder={t[lang].search}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full p-2 border border-gray-300 rounded h-12"
          />


          {/* Language */}
          <div className="relative ml-auto">
            <details className="relative" id="lang-menu">

              {/* Trigger (circle badge) */}
              <summary className="list-none cursor-pointer w-11 h-11 rounded-full overflow-hidden bg-white backdrop-blur-md border border-gray-300 shadow-md flex items-center justify-center">
                <div className="w-9 h-9 rounded-full overflow-hidden">
                  <img
                    src={lang === "fr" ? "/flags/fr.png" : "/flags/en.png"}
                    alt="language"
                    className="w-full h-full object-cover"
                  />
                </div>
              </summary>

              {/* Dropdown */}
              <div className="absolute left-1/2 -translate-x-1/2 mt-3 flex flex-col gap-2 z-50">

                {lang !== "fr" && (
                  <button
                    onClick={(e) => {
                      setLanguageInURL("fr");
                      (e.currentTarget.closest("details") as HTMLDetailsElement)
                        ?.removeAttribute("open");
                    }}
                    className="w-11 h-11 rounded-full bg-white backdrop-blur-md border border-gray-300 flex items-center justify-center"
                  >
                    <div className="w-9 h-9 rounded-full overflow-hidden">
                      <img
                        src="/flags/fr.png"
                        alt="FR"
                        className="w-full h-full object-cover"
                      />
                    </div>
                  </button>
                )}

                {lang !== "en" && (
                  <button
                    onClick={(e) => {
                      setLanguageInURL("en");
                      (e.currentTarget.closest("details") as HTMLDetailsElement)
                        ?.removeAttribute("open");
                    }}
                    className="w-11 h-11 rounded-full bg-white backdrop-blur-md border border-gray-300 flex items-center justify-center"
                  >
                    <div className="w-9 h-9 rounded-full overflow-hidden">
                      <img
                        src="/flags/en.png"
                        alt="EN"
                        className="w-full h-full object-cover"
                      />
                    </div>
                  </button>
                )}

              </div>
            </details>
          </div>

        </div>

        {/* ---------------- Range filters ---------------- */}
        <details className="mb-4 rounded border border-gray-300 bg-white text-gray-800" open={filtersActive || undefined}>
          <summary className="cursor-pointer select-none px-3 py-2 text-sm font-semibold">
            {t[lang].filters}
            {filtersActive && <span className="ml-2 text-blue-600">●</span>}
          </summary>
          <div className="flex flex-wrap items-center gap-x-8 gap-y-3 px-3 pb-3">
            <RangeSlider
              label={`🌶️ ${t[lang].difficulty}`}
              min={diffBounds[0]}
              max={diffBounds[1]}
              value={diffRange ?? diffBounds}
              accent="bg-red-500"
              onChange={(v) =>
                setDiffRange(v[0] <= diffBounds[0] + EPS && v[1] >= diffBounds[1] - EPS ? null : v)
              }
            />
            <RangeSlider
              label={`💻 ${t[lang].computer}`}
              min={compBounds[0]}
              max={compBounds[1]}
              value={compRange ?? compBounds}
              accent="bg-blue-500"
              onChange={(v) =>
                setCompRange(v[0] <= compBounds[0] + EPS && v[1] >= compBounds[1] - EPS ? null : v)
              }
            />
            <button
              onClick={resetFilters}
              disabled={!filtersActive}
              className="px-3 py-1 text-sm rounded border border-gray-300 hover:bg-gray-100 disabled:opacity-40 disabled:hover:bg-transparent"
            >
              {t[lang].resetFilters}
            </button>
          </div>
        </details>

        {/* ---------------- Gallery ---------------- */}
      <div className="grid gap-4 grid-cols-[repeat(auto-fill,minmax(320px,1fr))]">
        {filteredImages
          .sort((a, b) => (b.folderName ?? "").localeCompare(a.folderName ?? ""))
          .map((img) => (
            <div
              key={img.id}
              ref={img.folderName && img.id === Number(lastViewedPhoto) ? lastViewedPhotoRef : null}
              className="relative mb-5 cursor-pointer rounded-lg overflow-hidden shadow-md group flex flex-col"
              onClick={() => img.folderName && loadEnigma(img.folderName)}
            >
              <div className="bg-gray-700 text-white py-2 px-3 z-10">
                <div className="text-lg font-semibold leading-tight line-clamp-1">
                  {img[lang].title}
                </div>
              </div>
              <Image
                alt={`Photo ${img.id}`}
                src={img.src}
                placeholder="blur"
                blurDataURL={img.blurDataUrl}
                width={640}
                height={360}
                className="transform brightness-90 transition group-hover:brightness-110 object-cover"
              />
<div className="relative p-1 flex flex-nowrap gap-1 overflow-hidden bg-gray-600 text-white text-xs z-10" style={{height: '1.75rem'}}>
  {img[lang].tags?.map((tag) => (
    <span key={tag} className="px-2 py-0.5 bg-white/20 rounded-full backdrop-blur-sm whitespace-nowrap">
      {tag}
    </span>
  ))}
  <div className="absolute right-0 top-0 h-full w-16 bg-gradient-to-l from-gray-600 to-transparent pointer-events-none" />
</div>
            </div>
          ))}
      </div>
      </main>


      {/* ---------------- Overlay ---------------- */}
      {activeEnigma && (
        <div
          ref={overlayRef}
          className="fixed inset-0 z-50 bg-white text-black overflow-y-auto"
        >
{/* Header */}
<div className="fixed top-0 left-0 right-0 z-50 bg-white border-b border-gray-300">
  {/* Main header row */}
  <div className="flex justify-between items-center p-4 gap-4">
    <h2 className="text-lg font-semibold">{activeEnigma.title}</h2>
    <div className="flex gap-2">
      {/* Download button */}
      <div className="relative w-12 h-12 flex items-center justify-center">
        <button
          onClick={downloadSolution}
          disabled={downloading}
          className={`w-12 h-12 flex items-center justify-center 
            ${downloading ? "bg-gray-400" : "bg-green-500 hover:bg-green-600"} 
            text-white rounded-full font-bold transition text-2xl`}
          title={
            activeEnigma.folderName === "Introduction"
              ? t[lang].downloadTemplate
              : t[lang].downloadSolution
          }
        >
          ⤓
        </button>
        {downloading && (
          <div className="absolute inset-0 flex items-center justify-center">
            <svg
              className="animate-spin text-white"
              width="32"
              height="32"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="white"
                strokeWidth="4"
                fill="none"
              />
              <path
                className="opacity-75"
                fill="white"
                d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"
              />
            </svg>
          </div>
        )}
      </div>

      {/* Mail button */}
      <a
        href={`mailto:contact.enigmath@proton.me?subject=${encodeURIComponent(
          activeEnigma.folderName === "Introduction"
            ? t[lang].submitEnigma
            : activeEnigma.title
        )}&body=${activeEnigma.folderName === "Introduction"

            ? t[lang].submitEnigma_mail
            : t[lang].submitQA_mail
        }`}
        className="w-12 h-12 flex items-center justify-center bg-blue-500 hover:bg-blue-600 text-white rounded font-semibold transition text-2xl"
        title={

          activeEnigma.folderName === "Introduction"
            ? t[lang].submitEnigma
            : t[lang].submitQA
        }
      >
        ➤
      </a>

      {/* Close button */}
      <button
        onClick={closeEnigma}
        className="w-12 h-12 flex items-center justify-center bg-gray-200 hover:bg-gray-300 rounded text-gray-700 font-semibold transition text-2xl"
        title={t[lang].close}
      >
        ✕
      </button>
    </div>
  </div>
</div>


          {/* Scrollable content */}
          <div className="pt-28 max-w-4xl mx-auto px-6 py-6 flex flex-col gap-6">
{activeEnigma.folderName !== "Introduction" && (
  <div className="w-full text-xs text-gray-500 text-center">
    <span>{t[lang].by} </span>
    <span className="font-bold">{activeEnigma.author}</span>
    {`, ${t[lang].on} `}{activeEnigma.date}
  </div>
)}
            {/* Image */}
            <div className="flex-shrink-0 mx-auto">
              {activeEnigma.folderName === "Introduction" ? (
                <img src="/Introduction/logo.svg" alt="Logo" className="h-32 w-auto object-contain" />
              ) : (
                <Image
                  alt="Selected photo"
                  src={activeEnigma.src}
                  width={640}
                  height={360}
                  className="rounded-lg object-contain shadow-md"
                  placeholder="blur"
                />
              )}
            </div>

            {/* Tags */}
            {activeEnigma.folderName !== "Introduction" && (
              <div className="flex flex-wrap gap-1 justify-center">
                {images.find(img => img.folderName === activeEnigma.folderName)?.[lang].tags?.map((tag) => (
                  <span key={tag} className="px-2 py-0.5 bg-gray-200 text-gray-700 text-xs rounded-full">
                    {tag}
                  </span>
                ))}
              </div>
            )}

            {/* Markdown */}
            <div className="markdown-body w-full break-words whitespace-normal overflow-x-auto">
              <ReactMarkdown
                remarkPlugins={[remarkGfm, remarkMath]}
                rehypePlugins={[rehypeKatex]}
                components={{
                  ol: ({ node, ...props }) => <ol className="list-decimal ml-6 space-y-3" {...props} />,
                  li: ({ node, ...props }) => {
                    const line = node?.position?.start.line;
                    const inRangeQuestion = line !== undefined ? questionLines.get(line) : undefined;
                    // Highlight uses a box-shadow (no padding/border) so the text never shifts.
                    const stateClass =
                      inRangeQuestion === true
                        ? "bg-yellow-100 rounded shadow-[0_0_0_6px_#fef9c3]"
                        : inRangeQuestion === false
                        ? "opacity-40 grayscale"
                        : "";
                    return (
                      <li
                        className={`leading-relaxed transition-opacity ${stateClass}`}
                        {...props}
                      />
                    );
                  },
                  p: ({ node, ...props }) => <p className="mb-3" {...props} />,
                }}
              >
                {activeEnigma.text}
              </ReactMarkdown>
            </div>
          </div>
        </div>
      )}
      {toast && (
        <div
        className={`fixed bottom-6 left-1/2 -translate-x-1/2 bg-black text-white px-4 py-2 rounded-full shadow-lg z-50 text-sm transition-opacity duration-300
          ${toastVisible ? "opacity-100" : "opacity-0"}
        `}
        >
          {toast}
        </div>
      )}
    </>
  );
};

export default Home;

export async function getStaticProps() {
  const localImages = await getResults();

  const images: ImageProps[] = await Promise.all(
    localImages.map(async (img) => ({
      id: img.id,
      src: img.src,
      width: img.width,
      height: img.height,
      folderName: img.folderName,

      questions: img.questions ?? [],
      author: img.author ?? null,

      fr: {
        title: img.fr?.title ?? null,
        date: img.fr?.date ?? null,
        tags: img.fr?.tags ?? [],
      },

      en: {
        title: img.en?.title ?? null,
        date: img.en?.date ?? null,
        tags: img.en?.tags ?? [],
      },

      blurDataUrl: await getBase64ImageUrl(img),
    }))
  );

  return { props: { images } };
}