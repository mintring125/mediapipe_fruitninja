"""Procedural Sound Effects and Background Music Generator.

Uses NumPy to synthesize 8-bit retro sound waves (sine sweeps, white noise,
triangle arpeggios) and plays them via pygame.mixer. Does not require external audio files.
"""
from __future__ import annotations

from typing import Optional

import numpy as np
import pygame


class SoundManager:
    def __init__(self) -> None:
        self.enabled = False
        self.bgm_channel: Optional[pygame.mixer.Channel] = None
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.bgm_normal: Optional[pygame.mixer.Sound] = None
        self.bgm_slow: Optional[pygame.mixer.Sound] = None
        self.current_bgm_mode = "stop"  # "stop", "normal", "slow"

        try:
            # Safely initialize Pygame Mixer
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1)
            # Allocate channel 0 for loop BGM, leaving others for overlapping SFX
            self.bgm_channel = pygame.mixer.Channel(0)
            self.enabled = True
        except Exception as e:
            print(f"[SoundManager] 오디오 초기화 실패 (무음 모드로 시작): {e}")

        if self.enabled:
            try:
                self._generate_sounds()
            except Exception as e:
                print(f"[SoundManager] 사운드 합성 오류 (무음 모드로 시작): {e}")
                self.enabled = False

    def _generate_sounds(self) -> None:
        sample_rate = 44100

        # 1. Click (UI Button slice feedback)
        t = np.linspace(0, 0.12, int(sample_rate * 0.12), False)
        freq = np.linspace(400, 800, len(t))
        samples = np.sin(2 * np.pi * freq * t) * np.exp(-12 * t) * 0.3
        self.sounds["click"] = self._to_sound(samples)

        # 2. Slice (Swish cut sound)
        t = np.linspace(0, 0.08, int(sample_rate * 0.08), False)
        freq = np.linspace(2000, 500, len(t))
        samples = np.sin(2 * np.pi * freq * t) * np.exp(-20 * t) * 0.25
        self.sounds["slice"] = self._to_sound(samples)

        # 3. Bomb (Boom explosion sound)
        t = np.linspace(0, 0.4, int(sample_rate * 0.4), False)
        freq = np.linspace(180, 50, len(t))
        sine = np.sin(2 * np.pi * freq * t)
        noise = np.random.uniform(-1.0, 1.0, len(t))
        samples = (sine * 0.6 + noise * 0.4) * np.exp(-6 * t) * 0.75
        self.sounds["bomb"] = self._to_sound(samples)

        # 4. Mega Bomb (Heavy screen-clearing boom)
        t = np.linspace(0, 0.7, int(sample_rate * 0.7), False)
        freq = np.linspace(120, 30, len(t))
        sine = np.sin(2 * np.pi * freq * t)
        noise = np.random.uniform(-1.0, 1.0, len(t))
        samples = (sine * 0.5 + noise * 0.5) * np.exp(-3 * t) * 0.95
        self.sounds["mega_bomb"] = self._to_sound(samples)

        # 5. Hit (Boss Watermelon tap)
        t = np.linspace(0, 0.15, int(sample_rate * 0.15), False)
        freq = np.linspace(180, 60, len(t))
        samples = np.sin(2 * np.pi * freq * t) * np.exp(-15 * t) * 0.5
        self.sounds["hit"] = self._to_sound(samples)

        # 6. Combo (Chime/Bell)
        t = np.linspace(0, 0.35, int(sample_rate * 0.35), False)
        bell = np.sin(2 * np.pi * 1000 * t) + 0.5 * np.sin(2 * np.pi * 2000 * t)
        samples = bell * np.exp(-7 * t) * 0.35
        self.sounds["combo"] = self._to_sound(samples)

        # 7. Special item (Freeze/Frenzy arpeggio)
        t = np.linspace(0, 0.45, int(sample_rate * 0.45), False)
        freq = np.linspace(600, 1800, len(t))
        chime = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 1.5 * t)
        samples = chime * (1.0 - t / 0.45) * 0.3
        self.sounds["special"] = self._to_sound(samples)

        # 8. Alarm (Modulated siren sound for boss spawn)
        t = np.linspace(0, 1.0, int(sample_rate * 1.0), False)
        phase = 2 * np.pi * 600.0 * t - 40.0 * np.cos(2 * np.pi * 5.0 * t)
        samples = np.sin(phase) * 0.3
        fade = np.minimum(1.0, np.minimum(t / 0.05, (1.0 - t) / 0.1))
        samples *= fade
        self.sounds["alarm"] = self._to_sound(samples)

        # 9. Countdown Tick (Beep)
        t = np.linspace(0, 0.08, int(sample_rate * 0.08), False)
        freq = np.linspace(1000, 1000, len(t))
        samples = np.sin(2 * np.pi * freq * t) * np.exp(-30 * t) * 0.2
        self.sounds["tick"] = self._to_sound(samples)

        # 10. Countdown Start (Higher beep or whistle)
        t = np.linspace(0, 0.25, int(sample_rate * 0.25), False)
        freq = np.linspace(1500, 2000, len(t))
        samples = np.sin(2 * np.pi * freq * t) * np.exp(-10 * t) * 0.35
        self.sounds["start"] = self._to_sound(samples)

        # BGM Loops
        self.bgm_normal = self._generate_bgm(speed_factor=1.0)
        self.bgm_slow = self._generate_bgm(speed_factor=0.5)

    def _to_sound(self, samples_float: np.ndarray) -> pygame.mixer.Sound:
        clipped = np.clip(samples_float, -1.0, 1.0)
        samples_int16 = (clipped * 32767).astype(np.int16)
        
        # Detect active mixer channels (mono or stereo)
        mixer_info = pygame.mixer.get_init()
        if mixer_info is not None:
            channels = mixer_info[2]
            if channels == 2:
                # Duplicate mono wave to left and right channels for stereo mixer
                samples_stereo = np.column_stack((samples_int16, samples_int16))
                return pygame.sndarray.make_sound(samples_stereo)
                
        return pygame.sndarray.make_sound(samples_int16)

    def _generate_bgm(self, speed_factor: float) -> pygame.mixer.Sound:
        sample_rate = 44100

        # Retro A-minor arpeggio chord progression
        base_melody = [
            # Am
            (220.0, 0.25), (261.63, 0.25), (329.63, 0.25), (261.63, 0.25),
            (329.63, 0.25), (261.63, 0.25), (329.63, 0.25), (392.00, 0.25),
            # G
            (196.0, 0.25), (246.94, 0.25), (293.66, 0.25), (246.94, 0.25),
            (293.66, 0.25), (246.94, 0.25), (293.66, 0.25), (349.23, 0.25),
            # F
            (174.61, 0.25), (220.0, 0.25), (261.63, 0.25), (220.0, 0.25),
            (261.63, 0.25), (220.0, 0.25), (261.63, 0.25), (329.63, 0.25),
            # E
            (164.81, 0.25), (207.65, 0.25), (246.94, 0.25), (207.65, 0.25),
            (246.94, 0.25), (207.65, 0.25), (329.63, 0.25), (415.30, 0.25),
        ]

        all_samples = []
        for freq, duration in base_melody:
            scaled_freq = freq * speed_factor
            scaled_duration = duration / speed_factor

            n_samples = int(sample_rate * scaled_duration)
            t = np.linspace(0, scaled_duration, n_samples, False)

            # Triangle wave for retro melody lead
            wave = 2.0 * np.abs(2.0 * (t * scaled_freq - np.floor(t * scaled_freq + 0.5))) - 1.0
            # Square wave bass (one octave down)
            bass_freq = scaled_freq * 0.5
            bass_wave = np.sign(np.sin(2 * np.pi * bass_freq * t))

            mixed = wave * 0.65 + bass_wave * 0.35
            envelope = np.exp(-2.5 * t / scaled_duration)
            note_samples = mixed * envelope * 0.12  # Quiet BGM volume
            all_samples.append(note_samples)

        samples = np.concatenate(all_samples)
        return self._to_sound(samples)

    def play(self, name: str) -> None:
        if not self.enabled:
            return
        sound = self.sounds.get(name)
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def play_bgm(self, mode: str) -> None:
        if not self.enabled or self.bgm_channel is None:
            return

        if mode == self.current_bgm_mode:
            return

        self.current_bgm_mode = mode

        try:
            if mode == "stop":
                self.bgm_channel.stop()
            elif mode == "normal" and self.bgm_normal:
                self.bgm_channel.play(self.bgm_normal, loops=-1)
            elif mode == "slow" and self.bgm_slow:
                self.bgm_channel.play(self.bgm_slow, loops=-1)
        except Exception as e:
            print(f"[SoundManager] BGM 재생 오류: {e}")
