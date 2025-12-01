import { FFmpeg } from '@ffmpeg/ffmpeg';

import coreURL from '@ffmpeg/core?url';
import wasmURL from '@ffmpeg/core/wasm?url';

let ffmpeg: FFmpeg | null = null;
let loadingPromise: Promise<Boolean> | null = null;

/**
 * 初始化FFmpeg实例
 */
export async function initFFmpeg(): Promise<FFmpeg> {
  if (ffmpeg && ffmpeg.loaded) {
    console.log('♻️ Reusing existing FFmpeg instance');
    return ffmpeg;
  }

  if (loadingPromise) {
    await loadingPromise;
    return ffmpeg!;
  }

  console.log('🔧 Initializing new FFmpeg instance...');
  ffmpeg = new FFmpeg();

  loadingPromise = ffmpeg.load({
    coreURL,
    wasmURL,
  });

  try {
    await loadingPromise;
    console.log('✅ FFmpeg loaded successfully, loaded state:', ffmpeg.loaded);
    return ffmpeg!;
  } catch (error) {
    console.error('❌ Failed to load FFmpeg:', error);
    ffmpeg = null;
    loadingPromise = null;
    throw new Error(`Failed to load FFmpeg: ${error}`);
  }
}

/**
 * 合成视频和音频
 * @param videoBlob - 原始视频文件
 * @param audioBlob - 生成的音频文件
 * @returns 合成后的视频Blob
 */
export async function composeVideoWithAudio(
  videoBlob: Blob,
  audioBlob: Blob
): Promise<Blob> {
  try {
    const ff = await initFFmpeg();
    console.log('✅ FFmpeg instance obtained');

    // 写入输入文件
    console.log('📝 Writing video file...');
    await ff.writeFile('input.mp4', new Uint8Array(await videoBlob.arrayBuffer()));
    console.log('✅ Video file written');

    console.log('📝 Writing audio file...');
    await ff.writeFile('audio.mp3', new Uint8Array(await audioBlob.arrayBuffer()));
    console.log('✅ Audio file written');

    console.log('🎬 Starting FFmpeg execution...');

    // 使用FFmpeg合成视频和音频
    await ff.exec([
      '-i', 'input.mp4',
      '-i', 'audio.mp3',
      '-c:v', 'copy',
      '-c:a', 'aac',
      '-map', '0:v:0',
      '-map', '1:a:0',
      '-shortest',
      'output.mp4'
    ]);

    console.log('✅ FFmpeg execution completed');

    // 读取输出文件
    console.log('📖 Reading output file...');
    const data = await ff.readFile('output.mp4');
    const outputBlob = new Blob([data as any], { type: 'video/mp4' });
    console.log('✅ Output blob created, size:', outputBlob.size);

    // 清理临时文件
    console.log('🧹 Cleaning up temporary files...');
    try {
      await ff.deleteFile('input.mp4');
      await ff.deleteFile('audio.mp3');
      await ff.deleteFile('output.mp4');
      console.log('✅ Temporary files cleaned');
    } catch (cleanupErr) {
      console.warn('⚠️ Failed to cleanup files:', cleanupErr);
    }

    return outputBlob;
  } catch (error) {
    console.error('❌ Video composition failed:', error);
    throw new Error(`Video composition failed: ${error}`);
  }
}

/**
 * 获取视频时长（秒）
 * @param videoBlob - 视频文件
 * @returns 视频时长
 */
export function getVideoDuration(videoBlob: Blob): Promise<number> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(videoBlob);
    const video = document.createElement('video');
    video.src = url;
    video.onloadedmetadata = () => {
      URL.revokeObjectURL(url);
      resolve(video.duration);
    };
    video.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error('Failed to load video'));
    };
  });
}
