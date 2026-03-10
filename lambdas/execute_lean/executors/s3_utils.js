import { S3Client, PutObjectCommand } from "@aws-sdk/client-s3";
import { v4 as uuidv4 } from "uuid";

const s3Client = new S3Client();

const SupportedLanguage = {
  PYTHON: "python",
  JAVA: "java",
  C: "c",
  COQ: "coq",
  LEAN: "lean",
  MATHEMATICA: "mathematica",
};

async function uploadCodeToS3(generatedCode, language, fileName = uuidv4()) {
  const bucketName = "llm-generated-code";
  const s3Key = `${language}/${fileName}.txt`;

  try {
    const command = new PutObjectCommand({
      Bucket: bucketName,
      Key: s3Key,
      Body: generatedCode,
    });

    await s3Client.send(command);
    const url = `https://${bucketName}.s3.amazonaws.com/${s3Key}`;
    console.log("Uploaded code to s3, url: ", url);
    return url;
  } catch (error) {
    console.error("Failed to upload code to S3:", error);
    return null;
  }
}

export { uploadCodeToS3, SupportedLanguage };
