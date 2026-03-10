import express from "express";
import * as cp from "child_process";
import * as path from "path";
import { fileURLToPath } from "url";
import fs from "fs";
import os from "os";
import nocache from "nocache";
import anonymize from "ip-anonymize";
import rateLimit from "express-rate-limit";
import { uploadCodeToS3, SupportedLanguage } from "./s3_utils.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
app.use(express.json());
app.use(nocache());

const EXECUTION_TIMEOUT = 30000; // 30 seconds timeout

// Add constant for mathlib demo path
const MATHLIB_DEMO_PATH = path.join(
  __dirname,
  "..",
  "Projects",
  "lean-project"
);

const LEAN_PROJECT_PACKAGE = "LeanProject";

const getLeanProjectPackagePathFromFilename = (filename) => {
  return LEAN_PROJECT_PACKAGE + "." + filename.split(".")[0];
};

const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // limit each IP to 100 requests per windowMs
});

// Apply rate limiting to all routes
app.use(limiter);

function parseCode(code) {
  const files = {};
  let currentFile = null;
  let currentContent = [];

  try {
    const lines = code.split("\n");
    for (const line of lines) {
      const trimmedLine = line.trim();
      if (trimmedLine.startsWith("# Filename:")) {
        if (currentFile) {
          files[currentFile] = currentContent.join("\n");
        }
        currentFile = trimmedLine.split(":")[1].trim();
        currentContent = [];
      } else if (trimmedLine === "# --- END OF FILE ---") {
        if (currentFile) {
          files[currentFile] = currentContent.join("\n");
        }
        currentFile = null;
        currentContent = [];
      } else if (currentFile) {
        currentContent.push(line);
      }
    }

    if (currentFile) {
      files[currentFile] = currentContent.join("\n");
    }

    if (Object.keys(files).length === 0) {
      throw new Error("No files found in the code");
    }

    return files;
  } catch (error) {
    console.error("[parseCode] Error parsing code:", error);
    throw error;
  }
}

async function executeLean(code) {
  console.log(`[executeLean] Executing Lean with code`);
  console.log(`[executeLean] Working directory: ${MATHLIB_DEMO_PATH}`);

  let files;
  try {
    files = parseCode(code);
  } catch (error) {
    return {
      stdout: "",
      stderr: error.message,
      exitCode: 1,
    };
  }

  // Write all files to the same directory except for the main file, main file will be present in MATHLIB_DEMO_PATH
  const targetDir = path.join(MATHLIB_DEMO_PATH, LEAN_PROJECT_PACKAGE);
  const mainFilePath = path.join(MATHLIB_DEMO_PATH, "Main.lean");

  for (const [filename, content] of Object.entries(files)) {
    if (filename === "main.lean" || filename === "Main.lean") {
      await fs.promises.writeFile(mainFilePath, content);
      console.log(`[executeLean] Writing file: ${mainFilePath}`);
    } else {
      const tempFilePath = path.join(targetDir, filename);
      console.log(`[executeLean] Writing file: ${tempFilePath}`);
      await fs.promises.writeFile(tempFilePath, content);

      // Add a new line in LeanProject.lean to import the file
      const leanProjectPath = path.join(
        MATHLIB_DEMO_PATH,
        `${LEAN_PROJECT_PACKAGE}.lean`
      );
      await fs.promises.appendFile(
        leanProjectPath,
        `import ${getLeanProjectPackagePathFromFilename(filename)}\n`
      );
    }
  }

  return new Promise((resolve, reject) => {
    // Build the project first to compile all dependencies
    console.log("[executeLean] Building project...");
    const updateProcess = cp.spawnSync("lake", ["update"], {
      cwd: MATHLIB_DEMO_PATH,
    });

    if (updateProcess.status !== 0) {
      console.error(
        "[executeLean] Update failed:",
        updateProcess.stderr.toString()
      );
    }

    const buildProcess = cp.spawnSync("lake", ["build"], {
      cwd: MATHLIB_DEMO_PATH,
    });

    if (buildProcess.status !== 0) {
      console.error(
        "[executeLean] Build failed:",
        buildProcess.stderr.toString(),
        buildProcess.stdout.toString()
      );
    }

    console.log("[executeLean] Running main file...");
    const process = cp.spawn("lake", ["env", "lean", "--run", mainFilePath], {
      cwd: MATHLIB_DEMO_PATH,
    });

    let stdout = "";
    let stderr = "";
    let exitCode = null;
    const timeout = setTimeout(() => {
      console.log("[executeLean] Execution timeout reached");
      process.kill();
      reject(new Error("Execution timeout"));
    }, EXECUTION_TIMEOUT);

    process.stdout.on("data", (data) => {
      const output = data.toString();
      console.log("[executeLean] stdout:", output);
      if (!output.includes("error") && !output.includes("Error")) {
        stdout += output;
      } else {
        stderr += output;
      }
    });

    process.stderr.on("data", (data) => {
      const error = data.toString();
      console.log("[executeLean] stderr:", error);
      stderr += error;
    });

    process.on("close", (exitCode) => {
      console.log(`[executeLean] Process closed with exit code: ${exitCode}`);
      clearTimeout(timeout);
      resolve({ stdout, stderr, exitCode });
    });

    process.on("error", (error) => {
      console.error("[executeLean] Process error:", error);
      clearTimeout(timeout);
      reject(error);
    });
  }).finally(async () => {
    // Cleanup the temporary files
    for (const filename in files) {
      try {
        if (filename === "main.lean" || filename === "Main.lean") {
          await fs.promises.unlink(mainFilePath);
        } else {
          await fs.promises.unlink(
            path.join(MATHLIB_DEMO_PATH, LEAN_PROJECT_PACKAGE, filename)
          );
          // Remove the line from LeanProject.lean
          const leanProjectPath = path.join(
            MATHLIB_DEMO_PATH,
            `${LEAN_PROJECT_PACKAGE}.lean`
          );
          const leanProjectContent = await fs.promises.readFile(
            leanProjectPath,
            "utf-8"
          );
          const updatedContent = leanProjectContent.replace(
            `import ${getLeanProjectPackagePathFromFilename(filename)}\n`,
            ""
          );
          await fs.promises.writeFile(leanProjectPath, updatedContent);
        }
      } catch (error) {
        console.error(
          `[executeLean] Error cleaning up temp file: ${filename}`,
          error
        );
      }
    }
  });
}

app.post("/api/run", async (req, res) => {
  const { code } = req.body;

  if (!code) {
    console.log("[/api/run] No code provided");
    return res.status(400).json({ error: "No code provided" });
  }

  const ip = anonymize(req.ip);
  console.log(`[${new Date()}] Request received from - ${ip}`);
  console.log("[/api/run] Code received:", code);

  try {
    console.log("[/api/run] Executing Lean...");
    const { stdout, stderr, exitCode } = await executeLean(code);

    let codeUrl = null;
    if (!stderr && exitCode === 0) {
      // Only upload to S3 if there are no errors
      codeUrl = await uploadCodeToS3(code, SupportedLanguage.LEAN);
    }

    console.log(`[/api/run] Execution completed with exit code: ${exitCode}`);
    res.json({
      body: {
        generated_code: code,
        output: stdout,
        error: stderr || null,
        generated_code_url: codeUrl,
      },
    });
  } catch (error) {
    console.error("[/api/run] Error:", error);
    res.status(500).json({
      body: {
        generated_code: code,
        output: "",
        error: error.message,
        generated_code_url: null,
      },
    });
  }
});

// Health check endpoint
app.get("/health", (req, res) => {
  res.json({
    status: "ok",
    memory: {
      free: Math.round(os.freemem() / 1024 / 1024),
      total: Math.round(os.totalmem() / 1024 / 1024),
    },
  });
});

const PORT = process.env.PORT || 8080;
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
