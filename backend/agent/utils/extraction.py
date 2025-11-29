import base64
import math
import cv2
import numpy as np
import torch
import clip
from PIL import Image
import os
import logging
import json

from agent.utils import *


logger = logging.getLogger(__name__)

class FrameExtractor:
    def __init__(self, model):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, self.preprocess = clip.load(model, device=self.device)

    def extract(self, video_path, temp_dir):
        frames = self.__extract_frames(video_path, f"{temp_dir}/frames")
        embeds = self.__compute_embeddings(frames)
        segments = self.__segment_by_difference(embeds)
        segments = self.__merge_small_segments(segments, embeds)
        repr_indices = [self.__pick_representative(seg, embeds) for seg in segments]
        res = {}
        for i in range(len(segments)):
            s, e = segments[i]
            _, buf = cv2.imencode(".jpg", frames[repr_indices[i]])
            img = base64.b64encode(buf)
            res[(round(s * (1.0 / FRAME_PER_SECOND), 2), round(e * (1.0 / FRAME_PER_SECOND), 2))] = img
            logger.debug(f"Segment {i}: {s} - {e}, representative frame: {repr_indices[i]}")
            if SAVE_INTERMEDIATE:
                path = f"{temp_dir}/segment_info.json"
                with open(path, "w") as f:
                    json.dump([
                        {
                            "start_frame": s,
                            "end_frame": e,
                            "representative_frame": repr_indices[i],
                        }
                        for i, (s, e) in enumerate(segments)
                    ], f, indent=4)
        return res
    
    def __extract_frames(self, video_path, out_dir):
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        interval = max(int(fps / FRAME_PER_SECOND), 1)

        frames = []
        if SAVE_INTERMEDIATE:
            os.makedirs(out_dir, exist_ok=True)

        idx = 0
        save_idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if idx % interval == 0:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(rgb)
                if SAVE_INTERMEDIATE:
                    path = f"{out_dir}/frame_{save_idx:05d}.jpg"
                    Image.fromarray(rgb).save(path)
                save_idx += 1
            idx += 1

        return frames
    
    def __compute_embeddings(self, frames):
        vecs = []

        for f in frames:
            img = self.preprocess(Image.fromarray(f)).unsqueeze(0).to(self.device)
            with torch.no_grad():
                feat = self.model.encode_image(img)
                feat = feat / feat.norm(dim=-1, keepdim=True)
            vecs.append(feat.cpu().numpy()[0])

        return np.array(vecs)
    
    def __segment_by_difference(self, embeds):
        segments = []
        start = 0

        for i in range(1, len(embeds)):
            # 计算当前帧与当前段内所有帧的平均差异
            cur_vec = embeds[i]
            prev_vecs = embeds[start:i]
            avg_diff = np.mean([np.linalg.norm(cur_vec - v) for v in prev_vecs]) if len(prev_vecs) > 0 else 0
            if avg_diff > SEGMENT_DIFF_THRESHOLD:
                segments.append((start, i-1))
                start = i

        segments.append((start, len(embeds)-1))
        return segments
    
    def __segment_center(self, seg, embeds):
        s, e = seg
        return embeds[s:e+1].mean(axis=0)
    
    def __merge_small_segments(self, segments, embeds):
        segments = segments[:]  # copy
        min_frames = math.ceil(MIN_SEGMENT_SECONDS * FRAME_PER_SECOND)


        while True:
            changed = False
            new_segments = []
            i = 0

            while i < len(segments):
                s, e = segments[i]
                length = e - s + 1

                if length >= min_frames:
                    new_segments.append((s, e))
                    i += 1
                    continue

                cur_center = self.__segment_center((s, e), embeds)

                best_choice = None
                best_dist = 1e4

                if len(new_segments) > 0:
                    left_center = self.__segment_center(new_segments[-1], embeds)
                    d_left = np.linalg.norm(cur_center - left_center)
                    if d_left < best_dist:
                        best_dist = d_left
                        best_choice = 1

                if i + 1 < len(segments):
                    right_center = self.__segment_center(segments[i+1], embeds)
                    d_right = np.linalg.norm(cur_center - right_center)
                    if d_right < best_dist:
                        best_dist = d_right
                        best_choice = 2

                if best_choice is None:
                    new_segments.append((s, e))
                    i += 1
                    continue

                if best_choice == 1:
                    ls, le = new_segments[-1]
                    new_segments[-1] = (ls, e)
                    i += 1
                    changed = True
                else: 
                    rs, re = segments[i+1]
                    segments[i+1] = (s, re)
                    i += 1
                    changed = True

            segments = new_segments

            if not changed:
                break

        return segments
    
    def __pick_representative(self, seg, embeds):
        s, e = seg
        vecs = embeds[s:e+1]
        center = vecs.mean(axis=0)
        dists = np.linalg.norm(vecs - center, axis=1)
        best_idx = np.argmin(dists)
        return s + best_idx
    