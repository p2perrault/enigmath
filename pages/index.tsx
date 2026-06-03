// pages/index.tsx
import type { NextPage } from "next";
import Head from "next/head";
import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import getBase64ImageUrl from "../utils/generateBlurPlaceholder";
import type { ImageProps } from "../utils/types";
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
  difficulty: number | null;
  computer: number | null;
}

const Home: NextPage<{ images: ImageProps[] }> = ({ images }) => {
  const [lastViewedPhoto, setLastViewedPhoto] = useLastViewedPhoto();
  const lastViewedPhotoRef = useRef<HTMLDivElement>(null);
  const overlayRef = useRef<HTMLDivElement>(null);

  const [activeEnigma, setActiveEnigma] = useState<EnigmaData | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [searchQuery, setSearchQuery] = useState("");
  const [toast, setToast] = useState<string | null>(null);
  const [toastVisible, setToastVisible] = useState(false);
  const t = {
    fr: {
      search: "Rechercher...",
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
    try {
      const basePath =
      folderName === "Introduction"
      ? `/${encodeURIComponent(folderName)}`
      : `/enigmas/${encodeURIComponent(folderName)}`;
      
      const textResponse = await fetch(`${basePath}/${lang}/text.md`);
      const text = await textResponse.text();
      
      const srcJpg = `${basePath}/image.jpg`;
      const srcPng = `${basePath}/image.png`;
      
      const src =
      (await fetch(srcJpg, { method: "HEAD" }).then(res => res.ok).catch(() => false))
          ? srcJpg
          : srcPng;
          
          /* ---------- tags.txt ---------- */
          let title: string | undefined;
          let author: string | undefined;
          let date: string | undefined;
          let difficulty = 0;
          let computer = 0;
          
      try {
        const tagsResponse = await fetch(`${basePath}/${lang}/tags.txt`);
        if (tagsResponse.ok) {
          const raw = await tagsResponse.text();

          const parts = raw
            .split(/\r?\n/)
            .map((t) => t.trim())
            .filter((t) => t.length > 0);

          if (parts.length >= 1) {
            const n = Number(parts[0]);
            if (!isNaN(n)) difficulty = n;
          }

          if (parts.length >= 2) {
            const n = Number(parts[1]);
            if (!isNaN(n)) computer = n;
          }

          if (parts.length >= 3) {
            title = parts[2];
          }

          if (parts.length >= 4) {
            author = parts[3];
          }

          if (parts.length >= 5) {
            date = parts[4];
          }

        }
      } catch (err) {
        console.warn(`Failed to load tags.txt for ${folderName}`, err);
      }

      setActiveEnigma({
        src,
        text,
        folderName,
        title: title ?? "",
        author: author ?? "",
        date: date ?? "",
        difficulty,
        computer,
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
  const filteredImages = images.filter((img) => {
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

        {/* ---------------- Gallery ---------------- */}
      <div className="grid gap-4 grid-cols-[repeat(auto-fill,minmax(250px,1fr))]">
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
                <div className="relative">
                  <div className="absolute top-0 right-0 flex gap-0 whitespace-nowrap text-sm font-semibold">
                    {typeof img.difficulty === "number" && (
                      <span className="text-red-500">
                        🌶️<sup>{img.difficulty.toFixed(1)}</sup>
                      </span>
                    )}
                    {typeof img.computer === "number" && (
                      <span className="text-blue-500">
                        💻<sup>{img.computer.toFixed(1)}</sup>
                      </span>
                    )}
                  </div>
                  <div className="pr-20 text-lg font-semibold leading-tight line-clamp-1">
                    {img[lang].title}
                  </div>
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
            <div className="p-1 flex gap-1 overflow-hidden bg-gray-600 text-white text-xs z-10" style={{height: '1.75rem'}}>
              {img[lang].tags?.map((tag) => (
                <span key={tag} className="px-2 py-0.5 bg-white/20 rounded-full backdrop-blur-sm whitespace-nowrap">
                  {tag}
                </span>
              ))}
              <span className="px-2 py-0.5 bg-white/20 rounded-full backdrop-blur-sm whitespace-nowrap">...</span>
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
                  li: ({ node, ...props }) => <li className="leading-relaxed" {...props} />,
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

      difficulty: img.difficulty ?? 0,
      computer: img.computer ?? 0,
      author: img.author ?? null,
      date: img.date ?? null,

      fr: {
        title: img.fr?.title ?? null,
        tags: img.fr?.tags ?? [],
      },

      en: {
        title: img.en?.title ?? null,
        tags: img.en?.tags ?? [],
      },

      blurDataUrl: await getBase64ImageUrl(img),
    }))
  );

  return { props: { images } };
}