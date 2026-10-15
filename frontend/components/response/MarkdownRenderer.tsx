"use client";

import React from "react";
import { CodeBlock } from "../code/CodeBlock";

interface MarkdownRendererProps {
  content: string;
}

/**
 * Safe, zero-HTML-execution technical markdown and LaTeX notation parser.
 * Supports:
 * - Fenced code blocks (```python ... ```)
 * - Block mathematics ($$ ... $$)
 * - Inline mathematics ($ ... $)
 * - Headings (#, ##, ###)
 * - Unordered & ordered lists (*, -, 1.)
 * - Blockquotes (>)
 * - Inline code (` ... `)
 * - Bold (**text**) & italics (*text*)
 * - Tables (| a | b |)
 */
export const MarkdownRenderer: React.FC<MarkdownRendererProps> = ({
  content,
}) => {
  if (!content) return null;

  // Split into top-level blocks: code fences, math blocks, and regular text
  const blocks = splitContentIntoBlocks(content);

  return (
    <div className="prose-evo space-y-3 text-slate-200 text-sm leading-relaxed">
      {blocks.map((block, idx) => {
        if (block.type === "code") {
          return (
            <CodeBlock
              key={idx}
              code={block.content}
              language={block.lang || "python"}
            />
          );
        }

        if (block.type === "math-block") {
          return (
            <div key={idx} className="math-display">
              {block.content}
            </div>
          );
        }

        if (block.type === "table") {
          return <TableRenderer key={idx} raw={block.content} />;
        }

        return <ParagraphBlockRenderer key={idx} text={block.content} />;
      })}
    </div>
  );
};

interface Block {
  type: "text" | "code" | "math-block" | "table";
  content: string;
  lang?: string;
}

function splitContentIntoBlocks(raw: string): Block[] {
  const blocks: Block[] = [];
  const lines = raw.split("\n");
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];

    // Check fenced code block
    if (line.trim().startsWith("```")) {
      const lang = line.trim().slice(3).trim();
      const codeLines: string[] = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith("```")) {
        codeLines.push(lines[i]);
        i++;
      }
      blocks.push({
        type: "code",
        content: codeLines.join("\n"),
        lang: lang || "python",
      });
      i++;
      continue;
    }

    // Check display math block $$
    if (line.trim().startsWith("$$")) {
      const mathLines: string[] = [];
      // Could be single line $$ math $$ or multiline
      if (line.trim().endsWith("$$") && line.trim().length > 4) {
        blocks.push({
          type: "math-block",
          content: line.trim().slice(2, -2).trim(),
        });
        i++;
        continue;
      }
      i++;
      while (i < lines.length && !lines[i].trim().endsWith("$$")) {
        mathLines.push(lines[i]);
        i++;
      }
      if (i < lines.length && lines[i].trim().endsWith("$$")) {
        mathLines.push(lines[i].replace(/\$\$$/, ""));
      }
      blocks.push({
        type: "math-block",
        content: mathLines.join("\n").trim(),
      });
      i++;
      continue;
    }

    // Check table block (starts with |)
    if (line.trim().startsWith("|") && line.trim().endsWith("|")) {
      const tableLines: string[] = [line];
      i++;
      while (
        i < lines.length &&
        lines[i].trim().startsWith("|") &&
        lines[i].trim().endsWith("|")
      ) {
        tableLines.push(lines[i]);
        i++;
      }
      blocks.push({
        type: "table",
        content: tableLines.join("\n"),
      });
      continue;
    }

    // Accumulate regular text until next block boundary
    const textLines: string[] = [];
    while (
      i < lines.length &&
      !lines[i].trim().startsWith("```") &&
      !lines[i].trim().startsWith("$$") &&
      !(lines[i].trim().startsWith("|") && lines[i].trim().endsWith("|"))
    ) {
      textLines.push(lines[i]);
      i++;
    }

    if (textLines.length > 0) {
      blocks.push({
        type: "text",
        content: textLines.join("\n"),
      });
    }
  }

  return blocks;
}

const ParagraphBlockRenderer: React.FC<{ text: string }> = ({ text }) => {
  const lines = text.split("\n");
  const elements: React.ReactNode[] = [];
  let currentList: { type: "ul" | "ol"; items: string[] } | null = null;

  const flushList = () => {
    if (!currentList) return;
    if (currentList.type === "ul") {
      elements.push(
        <ul key={`ul-${elements.length}`} className="list-disc pl-5 my-2 space-y-1">
          {currentList.items.map((it, idx) => (
            <li key={idx}>{renderInlineFormatting(it)}</li>
          ))}
        </ul>
      );
    } else {
      elements.push(
        <ol key={`ol-${elements.length}`} className="list-decimal pl-5 my-2 space-y-1">
          {currentList.items.map((it, idx) => (
            <li key={idx}>{renderInlineFormatting(it)}</li>
          ))}
        </ol>
      );
    }
    currentList = null;
  };

  for (let idx = 0; idx < lines.length; idx++) {
    const line = lines[idx];
    const trimmed = line.trim();

    if (!trimmed) {
      flushList();
      continue;
    }

    // Headings
    if (trimmed.startsWith("### ")) {
      flushList();
      elements.push(
        <h3 key={`h3-${idx}`} className="text-base font-semibold text-slate-100 mt-3 mb-1">
          {renderInlineFormatting(trimmed.slice(4))}
        </h3>
      );
      continue;
    }
    if (trimmed.startsWith("## ")) {
      flushList();
      elements.push(
        <h2 key={`h2-${idx}`} className="text-lg font-bold text-slate-100 border-b border-slate-800 pb-1 mt-4 mb-2">
          {renderInlineFormatting(trimmed.slice(3))}
        </h2>
      );
      continue;
    }
    if (trimmed.startsWith("# ")) {
      flushList();
      elements.push(
        <h1 key={`h1-${idx}`} className="text-xl font-bold text-slate-100 mt-4 mb-2">
          {renderInlineFormatting(trimmed.slice(2))}
        </h1>
      );
      continue;
    }

    // Unordered List
    if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
      if (!currentList || currentList.type !== "ul") {
        flushList();
        currentList = { type: "ul", items: [] };
      }
      currentList.items.push(trimmed.slice(2));
      continue;
    }

    // Ordered List
    const matchOrdered = trimmed.match(/^(\d+)\.\s+(.*)$/);
    if (matchOrdered) {
      if (!currentList || currentList.type !== "ol") {
        flushList();
        currentList = { type: "ol", items: [] };
      }
      currentList.items.push(matchOrdered[2]);
      continue;
    }

    // Blockquote
    if (trimmed.startsWith("> ")) {
      flushList();
      elements.push(
        <blockquote
          key={`bq-${idx}`}
          className="border-l-2 border-cyan-500 pl-3 my-2 text-slate-400 italic bg-slate-900/40 py-1 rounded-r"
        >
          {renderInlineFormatting(trimmed.slice(2))}
        </blockquote>
      );
      continue;
    }

    // Normal paragraph line
    flushList();
    elements.push(
      <p key={`p-${idx}`} className="my-1.5">
        {renderInlineFormatting(line)}
      </p>
    );
  }

  flushList();
  return <div>{elements}</div>;
};

/**
 * Parses inline elements: `code`, $math$, **bold**, *italics*, and plain text.
 */
function renderInlineFormatting(text: string): React.ReactNode {
  // Regex splitting by math ($...$), code (`...`), bold (**...**), italics (*...*)
  const tokens = text.split(/(\$\$[^\$]+\$\$|\$[^\$]+\$|`[^`]+`|\*\*[^\*]+\*\*|\*[^\*]+\*)/g);

  return (
    <>
      {tokens.map((token, idx) => {
        if (!token) return null;

        // Display math within line
        if (token.startsWith("$$") && token.endsWith("$$")) {
          return (
            <span key={idx} className="math-display">
              {token.slice(2, -2)}
            </span>
          );
        }

        // Inline math
        if (token.startsWith("$") && token.endsWith("$")) {
          return (
            <span key={idx} className="math-inline">
              {token.slice(1, -1)}
            </span>
          );
        }

        // Inline code
        if (token.startsWith("`") && token.endsWith("`")) {
          return (
            <code
              key={idx}
              className="font-mono text-xs px-1.5 py-0.5 rounded bg-slate-800 text-cyan-300 border border-slate-700/60"
            >
              {token.slice(1, -1)}
            </code>
          );
        }

        // Bold
        if (token.startsWith("**") && token.endsWith("**")) {
          return (
            <strong key={idx} className="font-semibold text-slate-100">
              {token.slice(2, -2)}
            </strong>
          );
        }

        // Italics
        if (token.startsWith("*") && token.endsWith("*")) {
          return (
            <em key={idx} className="italic text-slate-300">
              {token.slice(1, -1)}
            </em>
          );
        }

        return <span key={idx}>{token}</span>;
      })}
    </>
  );
}

const TableRenderer: React.FC<{ raw: string }> = ({ raw }) => {
  const lines = raw.trim().split("\n");
  if (lines.length < 2) return null;

  const parseRow = (line: string) =>
    line
      .split("|")
      .map((c) => c.trim())
      .filter((_, idx, arr) => idx > 0 && idx < arr.length - 1);

  const header = parseRow(lines[0]);
  const rows = lines.slice(2).map(parseRow);

  return (
    <div className="overflow-x-auto my-3 rounded-lg border border-slate-800">
      <table className="min-w-full divide-y divide-slate-800 text-xs">
        <thead className="bg-slate-900/90 text-slate-200">
          <tr>
            {header.map((col, idx) => (
              <th key={idx} className="px-3 py-2 text-left font-semibold">
                {renderInlineFormatting(col)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800 bg-slate-950/50">
          {rows.map((row, rIdx) => (
            <tr key={rIdx} className="hover:bg-slate-900/40">
              {row.map((cell, cIdx) => (
                <td key={cIdx} className="px-3 py-2 text-slate-300">
                  {renderInlineFormatting(cell)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
