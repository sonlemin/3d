## The one owner of engine state that outlives a screen (AD-51, AD-59). Nothing carries over
## between nights (AD-4), but the tree pause and the mouse mode are global, so they are set
## here and only here. Main calls enter_screen() at every screen change; the pause overlay calls
## set_paused(); the night's warden calls capture_mouse() (story 1.3, until epic 5). Pause is
## not a screen change (AD-67): set_paused() resets nothing else.
## Since story 2.1 it also owns the audio buses: apply() puts the game's own layout in place and
## writes every bus value that comes from a constant, through SoundSetup. The settings layer
## (apply_settings(), story 2.9) and the window (epic 5) join later.
class_name EngineGlobals
extends RefCounted

## The game's own bus layout (AD-5), loaded once. The project's default layout stays the ear
## test's, untouched; apply() replaces it whenever the game runs.
const BUS_LAYOUT: AudioBusLayout = preload("res://watch/sound/watch_bus_layout.tres")

## DW-63 (story 2.2 D1): how long Main waits, in real time, between freeing every screen and
## quitting. Godot 4.7.2 logs a leak when a run quits while a stream still sounds, and the audio
## thread lets go of a stopped stream on its own clock, not on a frame: in the trial of 2026-12-02
## a wait of 10 frames still leaked once in 10 runs, and 100 ms or more leaked in none of 20 on a
## loaded machine. This is three times that.
const QUIET_BEFORE_QUIT_S: float = 0.3

## What a screen needs from the mouse.
enum ScreenKind {
	MENU,          ## Pointed at: the mouse is visible.
	FIRST_PERSON,  ## Mouse look (the lesson, the night): the mouse is captured.
}


## What was last asked of the mouse, by enter_screen() or capture_mouse(). The engine's own
## Input.mouse_mode cannot stand in for it: with no display it never reads as captured, so
## nothing that depends on it could be tested.
static var _mouse_captured: bool = false


## Puts the game's bus layout in place and every constant on it (AD-51; story 2.1 D8): at start,
## at each night build and on each return to a menu, never during a night. Whatever a night left
## on a bus (a slot's send, its shadow, its low-pass) is gone after it. Returns the setup problems
## and pushes nothing: Main reports those of its first call at start and ignores the later ones,
## which are the same. `layout` is the game's own unless a test hands in another.
static func apply(layout: AudioBusLayout = BUS_LAYOUT) -> PackedStringArray:
	return SoundSetup.install(layout)


## Clears the tree pause and sets the mouse for the kind of screen being entered.
static func enter_screen(tree: SceneTree, kind: ScreenKind) -> void:
	tree.paused = false
	capture_mouse(mouse_mode_for(kind) == Input.MOUSE_MODE_CAPTURED)


## Captures the mouse for mouse look, or frees it. Story 1.3 decision D2: the night's Esc frees
## it and a click takes it back, until epic 5's pause overlay.
static func capture_mouse(on: bool) -> void:
	_mouse_captured = on
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if on else Input.MOUSE_MODE_VISIBLE


## True when the mouse was last asked to be captured (mouse look is on). What the warden reads
## to tell a look from a pointer move.
static func mouse_captured() -> bool:
	return _mouse_captured


static func set_paused(tree: SceneTree, on: bool) -> void:
	tree.paused = on


static func mouse_mode_for(kind: ScreenKind) -> Input.MouseMode:
	return Input.MOUSE_MODE_CAPTURED if kind == ScreenKind.FIRST_PERSON else Input.MOUSE_MODE_VISIBLE
