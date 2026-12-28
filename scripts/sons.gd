extends Node
## Joue les effets et la musique. Tous les sons viennent de generateur/sons.py.

const FONDU := 0.8
const VOLUME_MUSIQUE := -9.0
## Volume de chaque effet, en décibels.
const VOLUMES := {
	tir = -17.0, tir_canon = -11.0, tir_laser = -19.0, impact = -17.0, explosion = -7.0, grosse_explosion = -3.0,
	choc = -3.0, piece = -13.0, bonus = -7.0, mission = -6.0, achat = -6.0, refus = -9.0, clic = -9.0,
	alerte = -9.0, alerte_boss = -9.0, bouclier = -5.0, nuage = -7.0, charge = -8.0, obus = -12.0,
}
const VOLUME_MOTEUR := -25.0

# Chargées au lancement, et pas avec preload : à la première ouverture du projet, elles ne sont pas encore importées.
var musique_menu: AudioStream = load("res://sons/musique_menu.ogg")
var musique_boss: AudioStream = load("res://sons/musique_boss.ogg")

var _effets := {}
var _moteur := AudioStreamPlayer.new()
var _pousse := false
var _platines: Array[AudioStreamPlayer] = [AudioStreamPlayer.new(), AudioStreamPlayer.new()]
var _fondu: Tween


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for bus: String in ["Musique", "Effets"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	for nom: String in VOLUMES:
		var lecteur := AudioStreamPlayer.new()
		lecteur.stream = load("res://sons/%s.wav" % nom)
		lecteur.volume_db = VOLUMES[nom]
		lecteur.max_polyphony = 4
		lecteur.bus = "Effets"
		add_child(lecteur)
		_effets[nom] = lecteur
	var boucle: AudioStreamWAV = load("res://sons/moteur.wav")
	boucle.loop_mode = AudioStreamWAV.LOOP_FORWARD
	boucle.loop_end = roundi(boucle.get_length() * boucle.mix_rate)
	_moteur.stream = boucle
	_moteur.volume_db = VOLUME_MOTEUR
	_moteur.bus = "Effets"
	add_child(_moteur)
	for platine in _platines:
		platine.bus = "Musique"
		add_child(platine)
	appliquer_options()


func _process(delta: float) -> void:
	if _moteur.playing:
		_moteur.stream_paused = get_tree().paused
		_moteur.pitch_scale = lerpf(_moteur.pitch_scale, 1.5 if _pousse else 1.0, 1.0 - exp(-8.0 * delta))


func jouer(nom: String, hauteur := 1.0) -> void:
	var lecteur: AudioStreamPlayer = _effets[nom]
	lecteur.pitch_scale = hauteur
	lecteur.play()


## Comme jouer(), avec une hauteur un peu différente à chaque fois, pour ne pas lasser.
func varier(nom: String) -> void:
	jouer(nom, randf_range(0.92, 1.08))


func moteur(pousse: bool) -> void:
	_pousse = pousse
	if not _moteur.playing:
		_moteur.play()


func couper_moteur() -> void:
	_moteur.stop()


## Passe en fondu à une autre musique. Ne fait rien si elle joue déjà.
func musique(morceau: AudioStream) -> void:
	if _platines[0].stream == morceau and _platines[0].playing:
		return
	(morceau as AudioStreamOggVorbis).loop = true
	_platines.reverse()
	if _fondu:
		_fondu.kill()
	_platines[0].stream = morceau
	_platines[0].volume_db = VOLUME_MUSIQUE - 30.0
	_platines[0].play()
	_fondu = create_tween().set_parallel()
	_fondu.tween_property(_platines[0], "volume_db", VOLUME_MUSIQUE, FONDU / 2.0)
	_fondu.tween_property(_platines[1], "volume_db", VOLUME_MUSIQUE - 40.0, FONDU)
	_fondu.chain().tween_callback(_platines[1].stop)


func appliquer_options() -> void:
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Musique"), not Sauvegarde.musique)
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Effets"), not Sauvegarde.effets)
