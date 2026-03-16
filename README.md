-- New main menu buttons, match food menu

# The Rat Cave: Reimagined — Development Roadmap

## 1) Project Identity

**Title:** The Rat Cave: Reimagined  
**Type:** Horror game remake (PySDL2)  
**Legacy:** Remake of the cancelled *The Rat Cave* by Chris Powell Games  
**Status:** Officially endorsed by Chris Powell

### Vision
Build a faithful-but-elevated remake with modern polish, smooth UI animation, creepy atmosphere, and progression systems that reward completion while preserving the original vibe.

### Tech Direction
- **Framework Choice:** **PySDL2**
- **Reason:** Low-level control without using a full game engine editor.
- **Approach:** Build custom systems for scene flow, UI, effects, save logic, and progression from scratch on top of SDL2.

---

## 2) Core Design Pillars

1. **Atmosphere First**  
   Every screen should feel “alive” (dust, flicker, subtle movement, moody transitions).

2. **Readable, Punchy UI**
   Clear navigation, fast interactions, and dramatic transitions.

3. **Progression That Feels Earned**  
   Unlock gates (Extras, Night 6, Custom Night) tied directly to player achievements.

4. **Quirky Personality**  
   Distinct touches (portrait reactions, parallax, dying-light transitions, stylized fades) to make menus memorable.

---

## 3) Main Menu Blueprint

## 3.1 Visual Composition
- **Background:** `assets/Art/Interfaces/Menu_Blank.png`
- **Ambient FX:**
  - Floating dust particles (slow random drift, layered depth)
  - Light flicker system (irregular intervals, short intensity dips)
- **Startup Animation:**
  - Fade in from black
  - Smooth zoom-out for cinematic reveal
  - Mouse-based parallax movement on top of zoom

## 3.2 Edge-Safe Parallax Rule
To prevent image borders from showing:
- Render background at slight overscan (example: 110–120% of viewport).
- Apply parallax offset with clamped bounds.
- Clamp formula should guarantee visible area never leaves source texture coverage.

**Implementation Note:**  
Use a parallax “max offset” derived from overscan margin:
- `max_x = (scaled_bg_width - screen_width) / 2`
- `max_y = (scaled_bg_height - screen_height) / 2`
- Clamp offset to `[-max_x, max_x]` and `[-max_y, max_y]`

## 3.3 Main Menu Buttons (exact order)
1. **New Game**
2. **Continue**
3. **Options**
4. **Extras**
5. **Custom night**

---

## 4) Menu Flow & Transitions

## 4.1 Continue Flow
- Clicking **Continue** opens **Night Selection** screen.
- Player may select:
  - Any completed night
  - The next uncompleted night
- Locked future nights remain disabled.

## 4.2 New Game Flow
When **New Game** is clicked:
1. Main menu fades out.
2. Include a “light dying” flicker effect during fade.
3. Move to loading sequence:
   - Show `assets/Art/Interfaces/morn.png`
   - Once loading completes, fade to `assets/Art/Interfaces/dark.png`
   - Hold briefly, then fade to black after a few seconds
4. Transition into gameplay intro/night start.

## 4.3 Global Transition Rules
- Use eased fades (avoid hard cuts except intentional horror stingers).
- Keep transition timings consistent across menu states.
- Allow skip for long non-essential transitions only if it doesn’t break mood.

---

## 5) Progression & Unlock Logic

## 5.1 Unlock Conditions
- **Extras menu:** locked until **Night 5 complete**
- **Night 6:** unlocks when **Night 5 complete**
- **Custom night:** locked until **Night 6 complete**

## 5.2 Save Flags (minimum)
```json
{
  "completed_nights": [1, 2, 3],
  "extras_unlocked": false,
  "night_6_unlocked": false,
  "custom_night_unlocked": false
}
```

## 5.3 Gate Evaluation Rules
- On every menu load, re-evaluate unlocks from completion data.
- Never hardcode button state; derive from save/profile flags.
- Disabled buttons should have clear visual difference (dimmed + no hover glow).

---

## 6) Extras Menu Plan

Extras becomes available after Night 5 and includes these buttons:

- **CHARACTERS**
- **JUMPSCARES**
- **BEHIND THE SCENES**
- **EVOLUTION**
- **COLLECTIBLE ITEMS**
- **ARCADE GAMES**

## 6.1 Section Intent
- **CHARACTERS:** bios, renders, turnarounds
- **JUMPSCARES:** replay gallery
- **BEHIND THE SCENES:** development art/video archive
- **EVOLUTION:** old-to-new remake comparisons
- **COLLECTIBLE ITEMS:** unlocked artifacts (VHS, posters, docs, etc.)
- **ARCADE GAMES:** side/minigame launcher

## 6.2 Extra Mini-Games (Token Unlocks)
Each mini-game unlocks in Extras via token spending.

1. **Ricky — Falling Cheese Catch**
   - Catch as much falling cheese as possible.
2. **Jolly — Horse Cactus Jump**
   - Endless jump timing challenge over cactuses.
3. **Layla — Piano Rhythm**
   - Hit the correct keys in time to perform accurately.
4. **Sally — Jump Rope**
   - Survive as many rope jumps as possible with Jolly and Layla.
5. **Carry — Bank Getaway Runner**
   - Obstacle run while escaping sheriff Jolly.

## 6.3 Token Economy Rules
- Tokens spawn around the building each night.
- **10 tokens** are required to unlock each mini-game.
- After all mini-games are unlocked, collecting **100 total tokens** grants a **main menu star** reward.

---

## 7) Custom Night Plan

## 7.1 Core Screen
- Display portraits of all Custom Night characters.
- Numeric controls adjust each character AI level.

## 7.2 Quirky Reaction Feature
- When AI number changes, portrait animates to “look toward player.”
- Add optional tiny stinger SFX + subtle highlight pulse for feedback.
- Keep animation short/snappy to avoid input lag feel.

## 7.3 UX Rules
- Instant visual response to value changes.
- Keyboard + mouse support.
- Preset buttons (optional future enhancement) for challenge configs.

---

## 8) Gameplay Structure Roadmap

## 8.1 Night Flow Structure
Each night follows a staged gameplay loop:

1. **Entry Moment**
   - Play SFX indicating the player has just entered the building.
2. **Freeroam Phase (Point-and-Click Navigation)**
   - Player moves between building areas by clicking hotspot buttons.
   - Night 1 objective: reach the office.
   - No roaming enemies during Night 1 freeroam.
3. **Office Lock-In Phase**
   - On arrival to office, player must pick up:
     - **Camera**
     - **Laptop**
   - Show cinematic text card indicating current night.
   - Gameplay shifts to office-locked survival (classic FNAF-style loop).
4. **Computer Room Task Pressure**
   - Start nightly file download job from office workflow.
   - Leave it running while handling threats.
   - Periodically return/check to prevent failure states.
5. **6AM Exit Phase**
   - Player exits the building.
   - Hostile encounters are countered using camera flash mechanics while traversing area backgrounds.

## 8.2 Camera Defense Mechanics
- Player must **aim** and **click on the character** to trigger an effective camera flash repel.
- Flash success requires target contact validation (hitbox/collider or screen-region check).
- Missed clicks consume action time and create vulnerability windows.

## 8.3 Background Parallax Aiming Spaces
- Traversal and encounter spaces use background images with overscan scaling.
- Mouse movement drives room-look parallax (simulating head movement).
- Camera aim must respect current parallax offset so targeting feels spatially consistent.

## 8.4 Flashlight Rules
- Flashlight is equipped by default.
- Flashlight has limited battery and uses drain/recharge logic.
- Flashlight does not occupy an inventory slot.

## 8.5 Inventory Rules (4 Slots)
- Inventory opens by moving cursor to top edge of screen (slide-down behavior).
- Total slots: **4**
- Item slot usage:
  - Flashlight: no slot (always equipped)
  - Camera: consumes slot
  - Laptop: consumes slot

## 8.6 Post-Night-1 Equipment Persistence
- After Night 1 completion:
  - Camera is available by default on future nights.
  - Laptop remains office-associated equipment for office gameplay phases.

## 8.7 Computer Room Download Objective
- Player uses a symbol card and must download nightly files to a computer.
- Required download amount increases each night.
- Download can be started from office interactions and left running.
- Player must check progress periodically in case of freeze events.
- If frozen, player must reactivate download to continue.
- If left frozen too long, system crashes and the nightly download restarts from the beginning.

---

## 9) Technical Architecture (PySDL2)

## 9.1 Scene System
Create a scene/state manager for:
- Boot/Intro
- Main Menu
- Night Selection
- Loading Sequence
- Options
- Extras
- Custom Night
- Gameplay Nights

## 9.2 Shared Systems
- **TransitionManager:** fades, flicker overlays, zoom interpolation
- **VFXManager:** dust particles, ambient overlays
- **SaveManager:** progression, unlock flags, persistence
- **AudioManager:** menu theme, SFX cues, transition stings
- **UI Components:** reusable button class (normal/hover/locked states)
- **FreeroamNavigationSystem:** hotspot-based node transitions between area screens
- **ObjectiveSystem:** per-night objectives (example: Night 1 “Reach the Office”)
- **InventoryUIController:** top-edge reveal, 4-slot data binding, equip/use rules
- **FlashlightBatterySystem:** drain, cooldown, recharge curve, HUD state
- **CameraRepelSystem:** aim validation, click-to-flash interaction, repel resolution
- **NightFlowDirector:** controls phase progression (Entry → Freeroam → Office → Computer Task → 6AM Exit)
- **CollectibleSpawnManager:** nightly collectible spawn selection and anti-duplicate control
- **CollectibleProgressTracker:** category totals, found-state persistence, completion checks
- **TokenEconomyManager:** token spawn logic, pickup tracking, spend/unlock transactions
- **MiniGameUnlockManager:** 10-token unlock gates and main-menu-star reward validation at 100 tokens
- **NightActivityDirector:** enforces canonical per-night character activity map
- **ComputerTaskSystem:** file download states (downloading/frozen/crashed/restarted/completed)

## 9.3 Data-Driven Config
Use JSON/YAML for:
- Menu button layouts
- Transition durations
- Unlock dependencies
- Character roster metadata (Custom Night/Extras)

---

## 10) Milestone Plan

## Phase 1 — Foundation
- Scene manager skeleton
- Main menu static layout
- Button interactions in exact required order
- Save file read/write scaffold

**Done when:** all primary screens open without crashes.

## Phase 2 — Menu Polish Pass
- Fade-in + smooth zoom-out startup
- Dust particles
- Light flicker behavior
- Mouse parallax with edge-safe clamping

**Done when:** menu presentation matches visual intent and no edge reveal occurs.

## Phase 3 — Flow & Loading Sequences
- Continue → Night Selection rules
- New Game dying-light fade
- `morn.png` → `dark.png` → black sequence

**Done when:** transitions are smooth and deterministic.

## Phase 4 — Progression Gating
- Night completion tracking
- Unlock logic for Extras/Night 6/Custom Night
- Locked vs unlocked UI states

**Done when:** all unlock conditions trigger exactly as specified.

## Phase 5 — Extras & Custom Night
- Extras hub + button routes
- Custom Night portrait grid + AI controls
- Portrait “look at player” reaction feature

**Done when:** both features are fully navigable and responsive.

## Phase 6 — QA, Balancing, and Performance
- Regression tests on menu flow
- Transition timing polish
- Input latency checks
- Performance profiling (particles + scaling + overlays)

**Done when:** stable 60 FPS target on test machine during menu-heavy scenes.

## Phase 7 — Freeroam + Objective Layer
- Area hotspot graph for point-and-click movement
- Entry SFX trigger and scene boot flow
- Night 1 objective tracking: reach office
- No-enemy freeroam rule enforcement for Night 1

**Done when:** Night 1 opens into freeroam and reliably transitions to office on objective completion.

## Phase 8 — Office Pickup + Inventory + Battery
- Office pickup interaction for Camera and Laptop
- Cinematic night text presentation
- Top-edge slide-down inventory UI (4 slots)
- Flashlight battery drain/recharge tuning

**Done when:** pickups, inventory visibility, and flashlight battery loop all work in one clean gameplay pass.

## Phase 9 — 6AM Exit Camera Defense
- 6AM phase transition from office to exit sequence
- Background parallax aiming during traversal
- Click-on-character camera repel checks
- Failure/success handling during exit route

**Done when:** player can complete 6AM exit by correctly aiming/flashing threats.

## Phase 10 — Enemy Core AI Integration
- Implement reusable enemy state machine (Roam → Detect → Chase/Pressure → Resolve)
- Add enemy phase activation gates (Freeroam, Office, 6AM Exit, Boss-only events)
- Build per-enemy tuning tables (speed, aggression, cooldowns, detect radius, grace windows)
- Integrate fail-state triggers and recovery rules

**Done when:** all enemies can be configured through one shared framework with predictable behavior transitions.

## Phase 11 — Counterplay Mechanics Integration
- Implement laptop audio lure system (targeted lure, cooldown, success/failure cases)
- Implement hide system (valid hide nodes, chase-break conditions, anti-abuse rules)
- Implement camera stun framework (single-stun enemies + multi-hit enemies like Mascot)
- Implement kill-timer pressure framework (Carry escalation cadence + reset behavior)
- Implement room-blocking/path denial logic (Sally)
- Implement camera-monitor interaction mechanics for locate-and-respond gameplay (Layla/Freddy/Foxy/Bonnie)

**Done when:** every referenced counter mechanic is playable and linked to the appropriate enemy kits.

## Phase 12 — Boss & MALIGN Encounter Scripting
- Script Mascot mini-boss encounter loop (3-hit repel requirement)
- Script MALIGN suite events and overlap handling:
  - Freddy music-box maintenance event
  - Bonnie hallucination camera swap punish
  - Foxy surveillance check pressure
  - Chica darkness flash checks
- Add boss audio cue priority/mixing (music and chase indicators)
- Run multi-threat balancing passes for fairness and readability

**Done when:** mini-boss and final boss mechanics are fully playable, readable, and stable under overlapping pressure.

## Phase 13 — Collectibles & Token Progression
- Implement collectible pools:
  - 11 Photographs
  - 11 Posters
  - 3 Documents
  - 7 VHS Tapes
- Distribute collectibles across Nights 2–6 with randomization and anti-duplicate rules.
- Ensure each Night 2–6 run offers at least 5 collectible opportunities.
- Implement token spawns and nightly pickup tracking.
- Implement 10-token mini-game unlock flow and 100-token main-menu-star reward.

**Done when:** collectibles and token rewards are fully persistent, balanced, and correctly gated.

## Phase 14 — Computer Room Task Loop
- Implement nightly symbol-card file download objective.
- Increase required file workload per night.
- Add freeze events requiring periodic manual reactivation.
- Add crash threshold and full restart consequence if ignored too long.
- Integrate with enemy pressure so task completion competes with survival decisions.

**Done when:** computer download objective is a stable recurring pressure mechanic from office gameplay.

## Phase 15 — Night Activity Canon Enforcement
- Apply canonical activity table to night scripting.
- Validate each night loads only intended character activity set.
- Adjust conflicting old assumptions in encounter scheduling.

**Done when:** Night 1–6 behavior lineup exactly matches the approved activity plan.

---

## 11) Asset Mapping (Current Key Files)

- Main Menu BG: `assets/Interfaces/Menus/Menu_Blank.png`
- Morning Loading Image: `assets/Interfaces/Loading/morn.png`
- Dark Loading Image: `assets/Interfaces/Loading/dark.png`
- Night Select Reference: `assets/Interfaces/Menus/NightSelection.png`
- Menu Music: `assets/Sounds/Menu Theme (Gateway).mp3`

## 11.1) Canonical Project Folder/File Organization (Mandatory)

Use this structure as source-of-truth for all new implementation work.

```text
RatCave/
├─ roadmap.md
├─ src/
│  ├─ main.py
│  ├─ core/
│  │  ├─ game.py
│  │  ├─ scene_manager.py
│  │  ├─ time.py
│  │  └─ constants.py
│  ├─ scenes/
│  │  ├─ boot_scene.py
│  │  ├─ menu_scene.py
│  │  ├─ night_select_scene.py
│  │  ├─ loading_scene.py
│  │  ├─ options_scene.py
│  │  ├─ extras_scene.py
│  │  ├─ custom_night_scene.py
│  │  └─ gameplay_scene.py
│  ├─ systems/
│  │  ├─ transition_manager.py
│  │  ├─ vfx_manager.py
│  │  ├─ save_manager.py
│  │  ├─ audio_manager.py
│  │  ├─ objective_system.py
│  │  ├─ inventory_controller.py
│  │  ├─ flashlight_battery_system.py
│  │  ├─ camera_repel_system.py
│  │  ├─ night_flow_director.py
│  │  ├─ collectible_spawn_manager.py
│  │  ├─ collectible_progress_tracker.py
│  │  ├─ token_economy_manager.py
│  │  ├─ mini_game_unlock_manager.py
│  │  ├─ night_activity_director.py
│  │  └─ computer_task_system.py
│  ├─ ui/
│  │  ├─ button.py
│  │  ├─ panel.py
│  │  ├─ inventory_bar.py
│  │  └─ custom_night_controls.py
│  ├─ gameplay/
│  │  ├─ freeroam/
│  │  │  ├─ navigation_graph.py
│  │  │  └─ hotspots.py
│  │  ├─ enemies/
│  │  │  ├─ enemy_state_machine.py
│  │  │  ├─ ricky.py
│  │  │  ├─ jolly.py
│  │  │  ├─ carry.py
│  │  │  ├─ layla.py
│  │  │  ├─ sally.py
│  │  │  ├─ mascot.py
│  │  │  └─ malign/
│  │  │     ├─ freddy.py
│  │  │     ├─ bonnie.py
│  │  │     ├─ foxy.py
│  │  │     └─ chica.py
│  │  └─ interactions/
│  │     ├─ camera_flash.py
│  │     ├─ laptop_lure.py
│  │     ├─ hide_system.py
│  │     └─ room_blocking.py
│  └─ data_access/
│     ├─ config_loader.py
│     └─ save_repository.py
├─ data/
│  ├─ config/
│  │  ├─ transitions.json
│  │  ├─ menu_layouts.json
│  │  ├─ unlock_rules.json
│  │  ├─ collectible_spawns.json
│  │  ├─ token_spawns.json
│  │  ├─ night_activity.json
│  │  ├─ enemy_tuning.json
│  │  └─ custom_night_roster.json
│  └─ saves/
│     └─ profile_01.json
├─ assets/
│  ├─ Areas/
│  ├─ Cameras/
│  ├─ Characters/
│  ├─ Collectibles/
│  ├─ Interfaces/
│  │  ├─ Menus/
│  │  ├─ Loading/
│  │  ├─ Custom Night/
│  │  ├─ Inventory/
│  │  └─ Laptop/
│  ├─ Sounds/
│  │  ├─ Music/
│  │  ├─ SFX/
│  │  ├─ UI/
│  │  └─ Ambience/
│  ├─ Fonts/
│  ├─ References/
│  ├─ BTS/
│  ├─ Media/
│  ├─ PDFs/
│  └─ Misc/
├─ tools/
│  ├─ validate_assets.py
│  ├─ build_manifest.py
│  └─ check_naming.py
├─ tests/
│  ├─ test_unlocks.py
│  ├─ test_scene_flow.py
│  └─ test_collectibles.py
└─ docs/
   ├─ design/
   ├─ lore/
   └─ technical/
```

## 11.2) Organization Rules (Non-Negotiable)

1. **No runtime path drift**
   - Runtime code must only load from canonical roots listed above.
   - Avoid hardcoded ad-hoc paths in scene/system files.

2. **Interface paths are standardized**
   - Use `assets/Interfaces/...` (not `assets/Art/Interfaces/...`).

3. **Asset naming standard (new files)**
   - `lower_snake_case` for new runtime asset filenames.
   - No spaces in new runtime filenames.
   - Keep legacy names only for archived/reference content (`BTS`, `References`, `Media`).

4. **One feature = one config home**
   - Layout/tuning/unlock/spawn logic must live in `data/config/*.json`.
   - Do not bury gameplay numbers in scene code.

5. **Scene/system split**
   - Scene files orchestrate flow.
   - System files hold reusable mechanics.
   - Enemy-specific behavior belongs under `src/gameplay/enemies/`.

6. **Archive vs runtime separation**
   - `BTS`, `References`, `Media`, and `PDFs` are non-runtime unless explicitly promoted.
   - Promotion requires naming normalization + config entry + QA pass.

7. **Validation before integration**
   - Any new asset batch should pass naming/path validation via tools in `/tools`.

---

## 12) QA Checklist (Feature Complete Criteria)

- [x] Main menu buttons appear in exact required order.
- [x] Continue opens Night Selection with correct unlocked choices.
- [ ] New Game triggers fade + dying-light flicker before loading sequence.
- [ ] `morn.png` appears first, then fades to `dark.png`, then to black.
- [ ] Extras locked before Night 5 completion.
- [ ] Night 6 unlocks immediately after Night 5 clear.
- [x] Custom Night unlocks immediately after Night 6 clear.
- [x] Custom Night portraits react to AI value changes.
- [ ] Dust/flicker/parallax all active on main menu.
- [x] Parallax never reveals image edges.
- [ ] Night start plays building-entry sound cue.
- [ ] Night 1 freeroam supports point-and-click area navigation.
- [ ] Night 1 blocks roaming enemies before office phase.
- [ ] Office requires collecting Camera and Laptop before lock-in loop starts.
- [ ] Inventory slides down from top edge and enforces 4-slot limit.
- [ ] Flashlight battery drains/recharges correctly and never uses inventory slot.
- [ ] 6AM exit sequence requires camera aiming + click-to-flash counterplay.
- [ ] Camera remains default after Night 1 while laptop stays office-linked.
- [ ] Collectibles are randomized and evenly spread across Nights 2–6.
- [ ] Nights 2–6 provide at least 5 collectible opportunities each.
- [ ] Collectible totals can reach 11 photos, 11 posters, 3 documents, 7 VHS with no duplicate corruption.
- [ ] Tokens spawn nightly and persist correctly across saves.
- [ ] Each mini-game unlocks exactly at 10 tokens.
- [ ] Main menu star unlocks at 100 tokens after all mini-games are unlocked.
- [ ] Computer download task file count increases each night.
- [ ] Freeze events require manual reactivation and crash if ignored too long.
- [ ] Night activity lineup matches canonical schedule (N1 Carry, N2 Ricky+Carry, N3 Mascot, N4 Sally+Layla+Jolly+Carry, N5 MALIGN, N6 All, N7 Custom Night).

---

## 13) Final Definition of Done

The roadmap is considered implemented when:
1. All required UI flows and unlock conditions are in-game and functioning.
2. Main menu has atmospheric motion (fade, zoom, dust, flicker, parallax) without visual artifacts.
3. Extras and Custom Night unlock exactly at the specified progression milestones.
4. Custom Night includes reactive portrait behavior tied to AI adjustments.
5. The full package feels polished, creepy, and unmistakably **The Rat Cave: Reimagined**.

---

## 14) Next Roadmap Expansion (Post-Core Build)

After the core roadmap is in production, expand planning with:

- **Night-by-night design docs** (Night 1–6):
  - AI behaviors
  - camera paths
  - fail states
  - pacing curves per hour block

- **Audio roadmap:**
  - layered ambience zones
  - transition stingers
  - UI interaction palette
  - dynamic tension scaling

- **Performance roadmap (PySDL2-specific):**
  - texture streaming strategy
  - render batching priorities
  - frame-time budget targets for menu and gameplay scenes

- **Content pipeline roadmap:**
  - art import standards
  - naming conventions
  - compression/resolution targets
  - versioning process for iterative replacements

---

## 15) Enemy Systems & Behaviors

## 15.1 Ricky
- **Activation Window:** Starts after Night 1 6AM and remains active from Night 2 onward.
- **Behavior:** Roams building routes and can enter chase if player is encountered.
- **Counterplay:**
  - Lure away using laptop audio.
  - Camera flash to apply temporary stun.
  - Use hide spots to break post-stun pursuit pressure.
- **Failure State:** Direct catch during active chase window.

## 15.2 Jolly
- **Behavior Role:** Ricky-style hunter with higher pressure.
- **Differences from Ricky:**
  - Faster pursuit tuning
  - Shorter reaction windows
  - Higher aggression/escalation values
- **Counterplay:** Same family as Ricky (lure, stun, hide), but tuned harder.
- **Failure State:** Catch during chase/failed response window.

## 15.3 Carry
- **Behavior:** Persistent follower pressure.
- **Threat Communication:** Dedicated audio cue while following player.
- **Kill Timer Mechanic:**
  - Timer starts when Carry is actively tracking.
  - Cue cadence accelerates as timer nears kill threshold.
- **Counterplay:** Camera flash stun resets/restarts Carry’s timer cycle.
- **Failure State:** Timer expiration while Carry remains unresolved.

## 15.4 Layla
- **Behavior:** Random area spawn challenge.
- **Player Task Loop:**
  1. Use cameras to identify Layla’s current room.
  2. Move quickly to that room.
  3. Flash Layla with camera.
- **Failure State:** If not flashed in time, Layla rushes player and kills immediately.

## 15.5 Sally
- **Behavior:** Area denial through camera-linked occupancy.
- **Room Block Mechanic:**
  - If Sally is present at a location, player cannot enter that location.
- **Counterplay:** Use office laptop audio lure to move Sally and reopen route access.
- **Failure State:** Pathing lock causing lethal pressure from other threats or missed objectives.

## 15.6 Mascot (Mini Boss)
- **Behavior:** Fast roaming hunter with Carry-like pursuit profile.
- **Encounter Rule:** Requires **3 camera flashes** to repel.
- **Audio Cue:** Mascot music indicates active chase/proximity pressure.
- **Failure State:** If 3-flash condition is not met during encounter, player is killed.

## 15.7 MALIGN Final Boss Suite

### Freddy
- Roams building with audible music-box cue.
- Music can stop unexpectedly.
- On stop event, player must locate Freddy via cameras and wind music box.
- Failure to maintain cycle results in lethal consequence/escalating boss pressure.

### Bonnie
- Randomly appears on cameras as a hallucination.
- Player must switch away from affected camera promptly.
- Failure causes temporary stun/debuff state.

### Foxy
- Anchored to Carry’s room.
- Requires regular camera checks to keep him contained.
- If released from Carry’s room, triggers immediate lethal threat.

### Chica
- Appears from darkness-based events.
- Must be dispelled with camera flash.
- Failure to flash quickly results in death.

---

## 16) Newly Referenced Mechanics (Now in Scope)

## 16.1 Laptop Audio Lure System
- Supports redirecting specific enemies (Ricky/Jolly/Sally).
- Includes cooldown, lure duration, and success radius rules.
- Requires clear UI/audio feedback when lure is active or unavailable.

## 16.2 Hide System
- Environment includes valid hide nodes/areas.
- Hiding can break chase based on enemy-specific logic and timing.
- Anti-cheese rules prevent permanent hiding abuse.

## 16.3 Chase State Machine
- Standardized states per enemy: Roam → Investigate/Detect → Chase → Resolve.
- Shared transitions with enemy-specific tuning overrides.

## 16.4 Camera Stun Framework
- Supports:
  - Single-hit stun enemies (Ricky/Jolly/Carry/Layla/Chica)
  - Multi-hit repel enemies (Mascot requires 3 flashes)
- Includes stun duration, immunity windows, and cooldown parameters.

## 16.5 Kill Timer Pressure Framework
- Supports escalating cadence cues and hard fail threshold (Carry pattern).
- Reset conditions defined by successful player counterplay.

## 16.6 Camera Network/Monitor Rules
- Rapid camera scanning is required for locate-response mechanics (Layla/Freddy/Foxy/Bonnie).
- Includes camera swap timing, event visibility windows, and false-signal handling where applicable.

## 16.7 Room Access Blocking Rules
- Supports temporary route denial states based on enemy occupancy (Sally pattern).
- Integrates with navigation graph so blocked nodes are non-selectable.

## 16.8 Boss Objective Event Framework
- Supports persistent objective interrupts during active nights (example: Freddy music-box upkeep).
- Includes objective prompts, urgency escalation, and fail outcomes.

## 16.9 Status Effect System
- Supports temporary stun/debuff states from enemy mechanics (Bonnie hallucination penalty).

---

## 17) Enemy & Boss QA Expansion Checklist

- [ ] Ricky lure, chase, stun, and hide-break behavior all function in sequence.
- [ ] Jolly uses Ricky logic family with correctly increased difficulty values.
- [ ] Carry follow cue cadence accelerates and timer resets properly on flash.
- [ ] Layla spawn-find-flash loop is readable and time-valid.
- [ ] Sally correctly blocks room entry and can be displaced via lure.
- [ ] Mascot requires exactly 3 valid flashes before disengage.
- [ ] Freddy music-stop event triggers locate-and-wind objective correctly.
- [ ] Bonnie hallucination punishes failure to camera-swap with temporary stun only.
- [ ] Foxy remains contained only with proper surveillance checks.
- [ ] Chica darkness encounter is countered only by timely camera flash.
- [ ] Multi-enemy overlaps remain fair, readable, and technically stable.

---

## 18) Next Step: Per-Enemy Tuning Pass

For each enemy, finalize:
- Base stats (speed, reaction windows, cooldowns)
- Night-by-night scaling curves
- Audio tell timing
- Counterplay leniency on lower nights vs strictness on higher nights
- Cross-enemy overlap limits for fairness

---

## 19) Collectibles Distribution Plan (Nights 2–6)

## 19.1 Collectible Pools
- **Photographs:** 11
- **Posters:** 11
- **Documents:** 3
- **VHS Tapes:** 7

## 19.2 Distribution Rules
- Collectibles only appear from **Night 2 through Night 6**.
- Placement is randomized each night from valid spawn sets.
- Category totals should be spread as evenly as possible across Nights 2–6.
- Each night should surface **5 or more collectible opportunities**.
- Already-collected items are removed from future spawn selection in the same save profile.

## 19.3 Save Tracking
- Persist per-item found state.
- Persist per-category progress counters.
- Expose completion status in Extras → Collectible Items.

---

## 20) Character Night Activity Canon (Overrides Previous Assumptions)

Use this schedule as source-of-truth for encounter planning:

- **Night 1:** Carry
- **Night 2:** Ricky, Carry
- **Night 3:** Mascot
- **Night 4:** Sally, Layla, Jolly, Carry
- **Night 5:** MALIGN
- **Night 6:** Custom Night

---

## 21) Computer Room Objective Spec

## 21.1 Core Task
- Player receives a symbol card each night.
- Nightly objective: download files from card to computer.

## 21.2 Escalation
- Required number/amount of files increases per night.

## 21.3 Interruption Loop
- Task can be started from office and left running.
- Computer can freeze while player is away.
- Player must periodically check and reactivate download when frozen.
- If freeze is ignored too long, computer crashes and current-night progress is reset.

## 21.4 Design Purpose
- Adds ongoing objective pressure that competes with survival/counterplay decisions.
- Forces route planning and risk management between defense and task upkeep.

---

## 22) Story & Lore Framework (Canon Integration)

## 22.1 Narrative Pillars
1. **Inherited Trauma**
   - Stacy is trapped in the aftermath of crimes she did not commit but cannot escape.
2. **Perception vs Reality**
   - Hallucinations and real supernatural manifestations overlap to create uncertainty.
3. **Legacy Contamination**
   - The Rat Cave is built on a physical and moral foundation poisoned by past violence.
4. **Memory Reconstruction**
   - Story is pieced together through diary entries, collectibles, and environmental clues.

## 22.2 Canon Timeline (Source-of-Truth)
- **1972:** Freddy Fazbear’s Pizza opens (Joseph Kane). Freddy/Bonnie/Chica/Foxy era begins.
- **1975:** John Williams is employed; family includes wife Jennifer, son Jake, daughter Stacy (born April 1975).
- **1976:** Jennifer dies in a car crash, accelerating John’s instability.
- **1978:** Jake dies in traffic incident after leaving Freddy’s; Stacy is removed from John’s care.
- **1979:** John kidnaps/murders children; victims are tied to mascot parts. John is arrested, later dies in prison. Freddy’s locations close.
- **1981:** Joseph Kane and Zack Robotics open The Rat Cave in Chicago using Rat Gang branding and Carry. Legacy Freddy parts (including contaminated storage remnants) are moved into Rat Cave storage.
- **1993:** Stacy Green (18) is hired at The Rat Cave, discovers John’s diary, and begins night work involving file-transfer tasks.

## 22.3 Protagonist Arc — Stacy Green
- **Setup:** Young worker trying to earn money, disconnected from her family history.
- **Inciting Discovery:** Finds John Williams’ diary in storage and becomes tied to buried truth.
- **Escalation:** Night shifts, fear, and hallucinations intensify while real supernatural pressure rises.
- **Climax (Night 5):** MALIGN event culminates in possession/takeover.
- **Aftermath:** Stacy survives physically but loses full bodily autonomy; Custom Night reflects recurring night terror and mental imprisonment.

## 22.4 Hallucination vs Supernatural Rules
- Stacy’s schizophrenia supports psychological horror framing.
- Not every threat is real at all times.
- **MALIGN-class manifestations are canonically real supernatural entities** and must be treated as true lethal conditions.
- Visual/audio language should distinguish states without removing all ambiguity.

## 22.5 Night-by-Night Story Beat Map
Aligned to approved activity canon:

- **Night 1 (Carry):**
  - Orientation night; Stacy enters building, learns workflow, and senses unease.
  - Minimal overt supernatural confirmation.
- **Night 2 (Ricky, Carry):**
  - Pursuit pressure begins; narrative hints that the building is “watching” her.
  - Early diary/collectible clues deepen John backstory.
- **Night 3 (Mascot):**
  - Escalation night with stronger active hostility.
  - Signals that threat behavior is organized, not random panic.
- **Night 4 (Sally, Layla, Jolly, Carry):**
  - Multi-entity pressure and route denial reinforce loss of control.
  - Story framing shifts from “bad shift” to active targeting.
- **Night 5 (MALIGN):**
  - Full lore convergence and supernatural confirmation.
  - Possession climax and irreversible transformation.
- **Night 6 (Custom Night framing):**
  - Interpreted as post-event nightmare recursion / inner captivity loop.
  - Mechanically open challenge, narratively a fractured continuation.

## 22.6 Collectibles as Lore Delivery
Collectibles should not only reward completion; they should structure story reveal cadence.

- **Photographs (11):**
  - Family, staff, and venue snapshots that establish timeline and emotional context.
- **Posters (11):**
  - Brand-era propaganda, character messaging, and “surface-level” corporate narrative.
- **Documents (3):**
  - High-value canon anchors (incident/legal/operational context).
- **VHS Tapes (7):**
  - Audio/visual memory fragments for tone shifts and key reveal beats.
- **John’s Diary Pages/Reads:**
  - Primary lens into John’s decline; staged so descent is understandable before atrocity is explicit.

## 22.7 Lore Reveal Gating Rules
- Early nights reveal context, not full truth.
- Mid nights reveal contradictions and unreliability.
- Night 5 locks in core truth and consequence.
- Optional collectibles enrich detail but must never break canon ordering or spoil climax too early.

## 22.8 Narrative Integration with Existing Mechanics
- **Computer Room Objective:** Diegetic task that keeps Stacy anchored in building systems while lore pressure escalates.
- **Camera/Flashlight/Navigation:** Should support “searching for truth while surviving” tone.
- **Enemy Behavior:** Audio cues and encounter logic should match narrative role (stalker, denial, hunt, possession pressure).

## 22.9 Story QA Checklist (Canon Consistency)
- [ ] Timeline references remain consistent with 1972/1975/1976/1978/1979/1981/1993 anchors.
- [ ] Stacy is consistently framed as John’s daughter and post-foster-care survivor.
- [ ] MALIGN is represented as real supernatural threat, not only hallucination.
- [ ] Night 5 always functions as the narrative climax point.
- [ ] Night 6/Custom framing preserves post-possession nightmare interpretation.
- [ ] Collectible reveal order does not spoil end-state lore prematurely.
- [ ] Diary excerpts maintain John’s progression from grief/paranoia to violence without contradictions.
