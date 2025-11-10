from flask import Flask, render_template, request, jsonify, session, redirect
from flask_socketio import SocketIO, emit, join_room, leave_room
from datetime import datetime
import random
import json
import os
import time
import threading
from threading import Thread

from ai_agents.chaos_ai import ChaosAI
from ai_agents.red_ai import RedAI
from ai_agents.blue_ai import BlueAI
from ai_agents.vertex_client import VertexClient
from ai_agents.terraform_generator import TerraformGenerator
from ai_agents.kubernetes_generator import KubernetesGenerator
from game.state_manager import GameStateManager
from game.infrastructure import Infrastructure
from game.scoring import Scoring
from game.commander_game import PlayerVsAIGame
from game.ai_vs_ai_edu import AIEduGame
from game.pvp_game import PlayerVsPlayerGame

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
socketio = SocketIO(app, async_mode='gevent', cors_allowed_origins=["http://localhost:5000", "http://127.0.0.1:5000", "http://localhost:5001", "http://127.0.0.1:5001"])

import os

# Initialize Vertex AI Client
PROJECT_ID = "searce-playground-v2"
LOCATION = "global"

vertex_client = VertexClient(PROJECT_ID, LOCATION)

game_state_manager = GameStateManager()
chaos_ai = ChaosAI(vertex_client)
red_ai = RedAI(vertex_client)
blue_ai = BlueAI(vertex_client)
terraform_generator = TerraformGenerator(vertex_client)
kubernetes_generator = KubernetesGenerator(vertex_client)
game_thread = None





def get_infrastructure_generator(technology=None):
    """Get the appropriate infrastructure generator based on technology selection"""
    if technology is None:
        technology = session.get('technology', 'terraform')  # Default to terraform

    if technology == 'kubernetes':
        return kubernetes_generator
    else:
        return terraform_generator

# Global game instance for progressive loading
edu_game_instance = None
commander_game_instance = None
player_vs_ai_game_instance = None
pvp_game_instance = None

def game_loop():
    """The main game loop."""
    while game_state_manager.get_state()['round_timer'] > 0:
        mode = game_state_manager.get_state()['mode']

        if mode == 'auto' or mode == 'pve':
            terraform_code = game_state_manager.get_state()['infrastructure']
            game_state_manager.game_state['vulnerable_code'] = terraform_code

            # Red AI attacks
            attack_result = red_ai.perform_attack(terraform_code)
            attack_success = attack_result.get('success', False)

            # Record attack statistics
            game_state_manager.record_attack(attack_success)

            # Enhanced attack messaging
            attack_type = attack_result.get('attack_type', 'Unknown')
            attack_description = Scoring.get_attack_description(attack_type, attack_success)
            game_state_manager.add_commentary("Red Team", attack_description)

            # Blue AI defends
            defense_result = blue_ai.defend(terraform_code, attack_result)
            defense_action = defense_result.get('defense_action', 'Monitoring')

            # Record defense statistics
            defense_success = defense_action != 'Monitoring'
            game_state_manager.record_defense(defense_success)

            # Enhanced defense messaging
            defense_description = Scoring.get_defense_description(defense_action)
            game_state_manager.add_commentary("Blue Team", defense_description)

            # Update Terraform code if defense was successful
            if defense_result and defense_result.get('terraform_code'):
                game_state_manager.game_state['infrastructure'] = defense_result.get('terraform_code', terraform_code)
                game_state_manager.game_state['secured_code'] = defense_result.get('terraform_code', terraform_code)

            # Calculate health impact
            health_impact = Scoring.calculate_health_impact(attack_result)
            if defense_success:
                defense_bonus = Scoring.calculate_defense_bonus(defense_result)
                health_impact += defense_bonus

            game_state_manager.update_health(health_impact)

            # Emit enhanced game state with statistics
            game_state = game_state_manager.get_state()
            game_state['stats'] = game_state_manager.get_game_stats()

            # Emit attack animation trigger for successful attacks
            if attack_success:
                socketio.emit('attack_animation', {
                    'type': attack_type,
                    'severity': abs(health_impact)
                })

            socketio.emit('game_update', game_state)

        time.sleep(15) # Attack interval
        game_state_manager.get_state()['round_timer'] -= 15

@socketio.on('start_game')
def start_game(data):
    global game_thread
    mode = data.get('mode', 'auto')
    game_state_manager.start_game(mode)
    
    # Generate initial infrastructure using appropriate generator
    generator = get_infrastructure_generator()
    technology = session.get('technology', 'terraform')

    if technology == 'kubernetes':
        infrastructure_code = generator.generate_kubernetes_infrastructure()
        game_state_manager.game_state['infrastructure'] = infrastructure_code
        game_state_manager.add_commentary("Chaos AI", "Initial infrastructure created with Kubernetes manifests.")
    else:
        terraform_code = chaos_ai.generate_infrastructure()
        infra = Infrastructure()
        infra.set_terraform_code(terraform_code)
        game_state_manager.game_state['infrastructure'] = terraform_code
        game_state_manager.add_commentary("Chaos AI", "Initial infrastructure created with Terraform code.")
    
    if game_thread is None or not game_thread.is_alive():
        game_thread = Thread(target=game_loop)
        game_thread.start()
        
    socketio.emit('game_update', game_state_manager.get_state())

@socketio.on('coach_blue')
def coach_blue(data):
    command = data.get('command')
    if command and game_state_manager.get_state()['mode'] == 'pve':
        # Map command to defense action
        command_mapping = {
            'patch_critical': 'Patch Critical',
            'monitor_traffic': 'Monitor Traffic',
            'firewall_lockdown': 'Firewall Lockdown'
        }

        defense_action = command_mapping.get(command, command)
        game_state_manager.add_commentary("Commander", f"Ordering Blue Team: {defense_action}")

        # Execute defense
        defense_result = blue_ai.defend(game_state_manager.get_state()['infrastructure'], command=command)

        # Record defense and calculate bonus
        defense_success = defense_action != 'Monitoring'
        game_state_manager.record_defense(defense_success)

        if defense_success:
            defense_bonus = Scoring.calculate_defense_bonus({'defense_action': defense_action})
            game_state_manager.update_health(defense_bonus)

        defense_description = Scoring.get_defense_description(defense_action)
        game_state_manager.add_commentary("Blue Team", defense_description)

        # Emit updated game state
        game_state = game_state_manager.get_state()
        game_state['stats'] = game_state_manager.get_game_stats()
        socketio.emit('game_update', game_state)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/technology_selection')
def technology_selection():
    mode = request.args.get('mode', 'ai_vs_ai')  # Default to ai_vs_ai if no mode specified
    return render_template('technology_selection.html', selected_mode=mode)

@app.route('/technology_selection/<tech>/<mode>')
def redirect_to_mode(tech, mode):
    """Redirect to the appropriate game mode with technology selection"""
    global pvp_game_instance, commander_game_instance, player_vs_ai_game_instance, edu_game_instance

    # Store technology choice in session
    session['technology'] = tech

    # Reset all game instances when technology changes to ensure fresh start
    pvp_game_instance = None
    commander_game_instance = None
    player_vs_ai_game_instance = None
    edu_game_instance = None

    # Redirect to the appropriate mode
    if mode == 'ai_vs_ai':
        return redirect('/ai_vs_ai_edu_view')
    elif mode == 'player_vs_ai':
        return redirect('/player_vs_ai_mode')
    elif mode == 'pvp':
        return redirect('/pvp_mode')
    else:
        return redirect('/')

@app.route('/test_ai')
def test_ai():
    prompt = "What is the capital of France?"
    response = vertex_client.generate_text(prompt)
    return f"AI Response: {response}"

@app.route('/ai_vs_ai_edu')
def ai_vs_ai_edu():
    blue_ai = BlueAI(vertex_client)  # Use real Blue AI for defense
    red_ai = RedAI(vertex_client)    # Use real Red AI for attacks
    game = AIEduGame(blue_ai, red_ai, chaos_ai, max_rounds=8)
    while not game.is_over():
        game.play_round()
    summary = {
        'history': game.get_history(),
        'winner': game.get_winner()
    }
    return jsonify(summary)

@app.route('/commander_mode_view')
def commander_mode_view():
    return render_template('commander_mode.html')

@app.route('/commander_mode_reset')
def commander_mode_reset():
    global commander_game_instance
    commander_game_instance = None
    return jsonify({"status": "Commander game reset"})

@app.route('/commander/start_round', methods=['POST'])
def commander_start_round():
    global commander_game_instance
    if commander_game_instance is None:
        blue_ai = BlueAI(vertex_client)
        red_ai = RedAI(vertex_client)
        commander_game_instance = PlayerVsAIGame(blue_ai, red_ai, chaos_ai, max_rounds=10)
    if commander_game_instance.is_over():
        return jsonify({"error": "Game is over."}), 400
    round_start_data = commander_game_instance.start_mission_briefing()
    if round_start_data:
        return jsonify(round_start_data)
    else:
        return jsonify({"error": "Failed to start new round."}), 500

@app.route('/commander/run_command', methods=['POST'])
def commander_run_command():
    global commander_game_instance
    if commander_game_instance is None or commander_game_instance.is_over():
        return jsonify({"error": "Game not started or is over."}), 400
    command = request.get_json().get('command', '')
    output_data = commander_game_instance.run_investigation_command(command)
    return jsonify(output_data)

@app.route('/commander/submit_hypothesis', methods=['POST'])
def commander_submit_hypothesis():
    global commander_game_instance
    if commander_game_instance is None or commander_game_instance.is_over():
        return jsonify({"error": "Game not started or is over."}), 400
    data = request.get_json()
    if not data:
        return jsonify({"error": "No defense option provided."}), 400

    chosen_option_id = data.get('chosen_option_id', 0)
    response_time = data.get('response_time', 60.0)

    round_data = commander_game_instance.execute_player_decision(chosen_option_id, response_time)
    if round_data and not round_data.get('error'):
        return jsonify(round_data)
    else:
        return jsonify({"error": round_data.get('error', 'Failed to execute defense.')}), 500

@app.route('/commander_mode_winner')
def commander_mode_winner():
    global commander_game_instance
    if commander_game_instance and commander_game_instance.is_over():
        return jsonify({"winner": commander_game_instance.get_winner()})
    return jsonify({"winner": "Game in progress"})

# Player vs AI Mode Routes
@app.route('/player_vs_ai_mode')
def player_vs_ai_mode():
    # Check if technology is selected
    technology = session.get('technology', 'terraform')
    return render_template('player_vs_ai_mode.html', technology=technology)

@app.route('/player_vs_ai/reset', methods=['POST'])
def player_vs_ai_reset():
    global player_vs_ai_game_instance
    player_vs_ai_game_instance = None
    return jsonify({"status": "Player vs AI game reset"})

@app.route('/player_vs_ai/start_briefing', methods=['POST'])
def player_vs_ai_start_briefing():
    global player_vs_ai_game_instance
    if player_vs_ai_game_instance is None:
        blue_ai = BlueAI(vertex_client)
        red_ai = RedAI(vertex_client)
        # Get technology from session
        technology = session.get('technology', 'terraform')
        # Get appropriate generator based on technology
        generator = get_infrastructure_generator(technology)
        player_vs_ai_game_instance = PlayerVsAIGame(blue_ai, red_ai, generator, max_rounds=8, technology=technology)

    if player_vs_ai_game_instance.is_over():
        return jsonify({"error": "Game is over."}), 400

    briefing_data = player_vs_ai_game_instance.start_mission_briefing()
    if briefing_data:
        return jsonify(briefing_data)
    else:
        return jsonify({"error": "Failed to start mission briefing."}), 500

@app.route('/player_vs_ai/start_analysis', methods=['POST'])
def player_vs_ai_start_analysis():
    global player_vs_ai_game_instance
    if player_vs_ai_game_instance is None or player_vs_ai_game_instance.is_over():
        return jsonify({"error": "Game not started or is over."}), 400

    analysis_data = player_vs_ai_game_instance.start_analysis_phase()
    if analysis_data and not analysis_data.get('error'):
        return jsonify(analysis_data)
    else:
        return jsonify({"error": analysis_data.get('error', 'Failed to start analysis phase.')}), 500

@app.route('/player_vs_ai/run_command', methods=['POST'])
def player_vs_ai_run_command():
    global player_vs_ai_game_instance
    if player_vs_ai_game_instance is None or player_vs_ai_game_instance.is_over():
        return jsonify({"error": "Game not started or is over."}), 400

    command = request.get_json().get('command', '')
    if not command:
        return jsonify({"error": "No command provided."}), 400

    output_data = player_vs_ai_game_instance.run_investigation_command(command)
    if output_data and not output_data.get('error'):
        return jsonify(output_data)
    else:
        return jsonify({"error": output_data.get('error', 'Failed to execute command.')}), 500

@app.route('/player_vs_ai/get_defense_options', methods=['POST'])
def player_vs_ai_get_defense_options():
    global player_vs_ai_game_instance
    if player_vs_ai_game_instance is None or player_vs_ai_game_instance.is_over():
        return jsonify({"error": "Game not started or is over."}), 400

    defense_data = player_vs_ai_game_instance.get_defense_options()
    if defense_data and not defense_data.get('error'):
        return jsonify(defense_data)
    else:
        return jsonify({"error": defense_data.get('error', 'Failed to get defense options.')}), 500

@app.route('/player_vs_ai/execute_decision', methods=['POST'])
def player_vs_ai_execute_decision():
    global player_vs_ai_game_instance
    if player_vs_ai_game_instance is None or player_vs_ai_game_instance.is_over():
        return jsonify({"error": "Game not started or is over."}), 400

    data = request.get_json()
    if not data:
        return jsonify({"error": "No decision data provided."}), 400

    chosen_option_id = data.get('chosen_option_id')
    response_time = data.get('response_time', 60.0)

    if chosen_option_id is None:
        return jsonify({"error": "No defense option selected."}), 400

    result_data = player_vs_ai_game_instance.execute_player_decision(chosen_option_id, response_time)
    if result_data and not result_data.get('error'):
        return jsonify(result_data)
    else:
        return jsonify({"error": result_data.get('error', 'Failed to execute decision.')}), 500

@app.route('/player_vs_ai/get_hint', methods=['POST'])
def player_vs_ai_get_hint():
    global player_vs_ai_game_instance
    if player_vs_ai_game_instance is None or player_vs_ai_game_instance.is_over():
        return jsonify({"error": "Game not started or is over."}), 400

    data = request.get_json()
    hint_type = data.get('hint_type', 'general') if data else 'general'

    hint = player_vs_ai_game_instance.get_hint(hint_type)
    return jsonify(hint)

@app.route('/player_vs_ai/get_statistics', methods=['GET'])
def player_vs_ai_get_statistics():
    global player_vs_ai_game_instance
    if player_vs_ai_game_instance is None:
        return jsonify({"error": "Game not started."}), 400

    stats = player_vs_ai_game_instance.get_game_statistics()
    return jsonify(stats)

@app.route('/player_vs_ai/get_winner')
def player_vs_ai_get_winner():
    global player_vs_ai_game_instance
    if player_vs_ai_game_instance and player_vs_ai_game_instance.is_over():
        return jsonify({"winner": player_vs_ai_game_instance.get_winner()})
    return jsonify({"winner": "Game in progress"})

@app.route('/ai_vs_ai_edu_view')
def ai_vs_ai_edu_view():
    # Check if technology is selected
    technology = session.get('technology', 'terraform')
    return render_template('ai_vs_ai_edu.html', technology=technology)

@app.route('/ai_vs_ai_edu_round/<int:round_num>')
def ai_vs_ai_edu_round(round_num):
    global edu_game_instance

    # Get technology from session
    technology = session.get('technology', 'terraform')

    # Initialize game if not exists
    if edu_game_instance is None:
        blue_ai = BlueAI(vertex_client)
        red_ai = RedAI(vertex_client)
        # Get appropriate generator based on technology
        generator = get_infrastructure_generator(technology)
        edu_game_instance = AIEduGame(blue_ai, red_ai, generator, max_rounds=8, technology=technology)

    # Play rounds until we reach the requested round
    while edu_game_instance.current_round < round_num and not edu_game_instance.is_over():
        edu_game_instance.play_round()

    # Return the specific round data
    if round_num <= len(edu_game_instance.history):
        return jsonify(edu_game_instance.history[round_num - 1])
    else:
        return jsonify({"error": "Round not found"}), 404

@app.route('/ai_vs_ai_edu_winner')
def ai_vs_ai_edu_winner():
    global edu_game_instance
    if edu_game_instance:
        return jsonify({"winner": edu_game_instance.get_winner()})
    return jsonify({"winner": "Unknown"})

@app.route('/ai_vs_ai_edu_reset')
def ai_vs_ai_edu_reset():
    global edu_game_instance
    edu_game_instance = None
    return jsonify({"status": "Game reset"})

# Player vs Player Mode Routes
@app.route('/pvp_mode')
def pvp_mode():
    # Check if technology is selected
    technology = session.get('technology', 'terraform')
    return render_template('pvp_mode.html', technology=technology)

# Serve React static files
@app.route('/static/pvp/<path:filename>')
def pvp_static(filename):
    return app.send_static_file(f'pvp/{filename}')

@app.route('/team_selection')
def team_selection():
    return render_template('team_selection.html')

@app.route('/pvp/red_team')
def red_team():
    return render_template('red_team.html')

@app.route('/pvp/blue_team')
def blue_team():
    return render_template('blue_team.html')

@app.route('/pvp/game_state')
def get_game_state():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    return jsonify(pvp_game_instance.get_game_state())

@app.route('/pvp/get_files')
def get_files():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    return jsonify({"files": pvp_game_instance.repository_code})

@app.route('/pvp/get_file')
def get_file():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    file_name = request.args.get('file')
    if not file_name:
        return jsonify({"error": "Missing file parameter"}), 400

    if file_name in pvp_game_instance.repository_code:
        return jsonify({"content": pvp_game_instance.repository_code[file_name]})
    else:
        return jsonify({"error": "File not found"}), 404

@app.route('/pvp/start_game', methods=['POST'])
def pvp_start_game():
    global pvp_game_instance
    # Get technology from session
    technology = session.get('technology', 'terraform')

    # Always create a new instance to ensure technology is properly applied
    # or if the technology has changed
    if pvp_game_instance is None or pvp_game_instance.technology != technology:
        blue_ai = BlueAI(vertex_client)
        red_ai = RedAI(vertex_client)
        # Get appropriate generator based on technology
        generator = get_infrastructure_generator(technology)
        pvp_game_instance = PlayerVsPlayerGame(red_ai, blue_ai, generator, max_time_minutes=30, technology=technology)

    result = pvp_game_instance.start_game()
    socketio.emit('pvp_game_update', pvp_game_instance.get_game_state())
    return jsonify({"success": True, **result})

@app.route('/pvp/join_team', methods=['POST'])
def pvp_join_team():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    data = request.get_json()
    player_id = data.get('player_id')
    team = data.get('team')

    if not player_id or not team:
        return jsonify({"error": "Missing player_id or team"}), 400

    success = pvp_game_instance.add_player(player_id, team)
    if success:
        socketio.emit('pvp_player_joined', {
            "player_id": player_id,
            "team": team
        })
        socketio.emit('pvp_game_update', pvp_game_instance.get_game_state())
        return jsonify({"success": True})
    else:
        return jsonify({"error": "Failed to join team"}), 400

@app.route('/pvp/game_state', methods=['GET'])
def pvp_get_game_state():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    return jsonify({
        "success": True,
        "game_state": pvp_game_instance.get_game_state()
    })

@app.route('/pvp/get_file', methods=['POST'])
def pvp_get_file():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    data = request.get_json()
    file_path = data.get('file_path')

    if not file_path:
        return jsonify({"error": "Missing file_path"}), 400

    result = pvp_game_instance.get_file_content(file_path)
    return jsonify(result)

@app.route('/pvp/report_bug', methods=['POST'])
def pvp_report_bug():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    data = request.get_json()
    team = data.get('team')
    file_name = data.get('file')
    line_number = data.get('line')

    result = pvp_game_instance.report_bug_by_line(team, file_name, line_number)

    if result.get('success'):
        # Emit update to all clients
        socketio.emit('vulnerability_discovered', {
            'team': team,
            'vulnerability': result['vulnerability']
        })

        # Emit game state update
        socketio.emit('game_update', pvp_game_instance.get_game_state())

    return jsonify(result)

@app.route('/pvp/fix_bug', methods=['POST'])
def pvp_fix_bug():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    data = request.get_json()
    file_name = data.get('file')
    content = data.get('content')

    result = pvp_game_instance.fix_bug_by_content(file_name, content)

    if result.get('success'):
        # Emit update to all clients
        for fix in result['fixes']:
            socketio.emit('vulnerability_fixed', {
                'team': 'blue',
                'vulnerability_type': fix['vulnerability_type']
            })

        # Emit game state update
        socketio.emit('game_update', pvp_game_instance.get_game_state())

    return jsonify(result)

@app.route('/pvp/ai_assistance', methods=['POST'])
def pvp_ai_assistance():
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    data = request.get_json()
    player_id = data.get('player_id')
    team = data.get('team')
    query = data.get('query')

    result = pvp_game_instance.get_ai_assistance(player_id, team, query)
    return jsonify(result)

@app.route('/pvp/validate_suggestion', methods=['POST'])
def pvp_validate_suggestion():
    """Validate player suggestions and award points for correct answers"""
    global pvp_game_instance
    if pvp_game_instance is None:
        return jsonify({"error": "Game not started"}), 400

    data = request.get_json()
    player_id = data.get('player_id')
    team = data.get('team')
    suggestion = data.get('suggestion')
    current_file = data.get('current_file', 'main.tf')

    if not suggestion:
        return jsonify({"error": "No suggestion provided"}), 400

    result = pvp_game_instance.validate_player_suggestion(player_id, team, suggestion, current_file)
    return jsonify(result)

@app.route('/pvp/reset', methods=['POST'])
def pvp_reset():
    global pvp_game_instance
    pvp_game_instance = None
    # Also clear the session technology to force fresh selection
    session.pop('technology', None)
    return jsonify({"status": "PvP game reset", "technology_cleared": True})

@app.route('/pvp/force_reset', methods=['POST'])
def pvp_force_reset():
    """Force reset PvP game with technology refresh"""
    global pvp_game_instance
    pvp_game_instance = None
    technology = request.json.get('technology', 'terraform') if request.json else 'terraform'
    session['technology'] = technology
    return jsonify({"status": "PvP game force reset", "technology": technology})

# New API routes for React PvP mode
@app.route('/api/rooms', methods=['POST'])
def create_room():
    import random
    import string
    room_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return jsonify({"success": True, "roomId": room_id})

@app.route('/api/rooms/<room_id>/join', methods=['POST'])
def join_room_api(room_id):
    data = request.get_json()
    player_name = data.get('playerName')
    return jsonify({"success": True, "message": f"Player {player_name} joined room {room_id}"})

# New PvP Mode - Complete Rewrite
# Global rooms storage for new PvP system
pvp_rooms = {}
pvp_timers = {}

class PvPRoom:
    def __init__(self, room_id, technology='terraform'):
        self.room_id = room_id
        self.technology = technology  # Store technology selection
        self.players = {}  # {session_id: player_data}
        self.red_player = None
        self.blue_player = None
        self.game_started = False
        self.timer = 900  # 15 minutes
        self.start_time = None
        self.files = {}
        self.vulnerabilities = []
        self.red_score = 0
        self.blue_score = 0
        self.red_tries = {player_id: 3 for player_id in []}  # Will be populated when players join
        self.blue_tries = {player_id: 3 for player_id in []}
        self.bugs_fixed = 0
        self.exploits_found = 0
        self.total_bugs = 8

        # Generate content based on technology
        self.generate_game_content()

    def add_player(self, socket_id, team, player_name='Anonymous', session_id=None):
        if not session_id:
            session_id = socket_id

        if team == 'red' and self.red_player is None:
            self.red_player = session_id
            self.red_tries[session_id] = 3
            self.players[session_id] = {
                'team': 'red',
                'session_id': session_id,
                'socket_id': socket_id,
                'player_name': player_name,
                'score': 0,
                'tries_remaining': 3
            }
            return True
        elif team == 'blue' and self.blue_player is None:
            self.blue_player = session_id
            self.blue_tries[session_id] = 3
            self.players[session_id] = {
                'team': 'blue',
                'session_id': session_id,
                'socket_id': socket_id,
                'player_name': player_name,
                'score': 0,
                'tries_remaining': 3
            }
            return True
        return False

    def can_start_game(self):
        return self.red_player is not None and self.blue_player is not None

    def start_game(self):
        if self.can_start_game() and not self.game_started:
            self.game_started = True
            self.start_time = time.time()
            self.generate_game_content()
            return True
        return False

    def generate_game_content(self):
        """Generate technology-specific game content with 8 distributed vulnerabilities"""
        if self.technology == 'kubernetes':
            self._generate_kubernetes_content()
        else:
            self._generate_terraform_content()

    def _generate_terraform_content(self):
        """Generate Terraform files with exactly 8 bugs for fast loading"""
        self.files = {
            'main.tf': '''# Main Terraform Configuration
terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# VPC Network
resource "google_compute_network" "vpc_network" {
  name                    = "main-vpc"
  auto_create_subnetworks = false
  routing_mode           = "REGIONAL"
}''',

            'firewall.tf': '''# Firewall Rules Configuration
resource "google_compute_firewall" "allow_ssh" {
  name    = "allow-ssh"
  network = google_compute_network.vpc_network.name

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  source_ranges = ["0.0.0.0/0"]  # BUG 1: SSH open to entire internet
  target_tags   = ["ssh-server"]
}

resource "google_compute_firewall" "allow_http" {
  name    = "allow-http"
  network = google_compute_network.vpc_network.name

  allow {
    protocol = "tcp"
    ports    = ["80", "443", "8080", "3000", "9000"]  # BUG 2: Too many ports exposed
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["web-server"]
}

resource "google_compute_firewall" "allow_internal" {
  name    = "allow-internal"
  network = google_compute_network.vpc_network.name

  allow {
    protocol = "tcp"
    ports    = ["0-65535"]  # BUG 3: All internal ports open
  }

  source_ranges = ["10.0.0.0/8"]
}''',

            'compute.tf': '''# Compute Instance Configuration
resource "google_compute_instance" "web_server" {
  name         = "web-server-001"
  machine_type = "e2-medium"
  zone         = "us-central1-a"

  boot_disk {
    initialize_params {
      image = "ubuntu-os-cloud/ubuntu-2004-lts"
      size  = 20
      type  = "pd-standard"  # BUG 4: No encryption specified
    }
  }

  network_interface {
    network    = google_compute_network.vpc_network.name
    subnetwork = google_compute_subnetwork.main_subnet.name
    access_config {
      # Ephemeral public IP
    }
  }

  # BUG 5: Hardcoded SSH keys in metadata
  metadata = {
    ssh-keys = "ubuntu:ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQ... user@example.com"
    startup-script = <<-EOF
      #!/bin/bash
      apt-get update
      apt-get install -y apache2
      systemctl start apache2
      systemctl enable apache2
    EOF
  }

  tags = ["web-server", "ssh-server"]

  # BUG 6: No service account specified - uses default
}''',

            'networking.tf': '''# Networking Configuration
resource "google_compute_subnetwork" "main_subnet" {
  name          = "main-subnet"
  ip_cidr_range = "10.0.1.0/24"
  region        = "us-central1"
  network       = google_compute_network.vpc_network.name

  # BUG 7: Private Google Access disabled
  private_ip_google_access = false

  secondary_ip_range {
    range_name    = "pods"
    ip_cidr_range = "10.1.0.0/16"
  }
}

resource "google_compute_router" "main_router" {
  name    = "main-router"
  region  = "us-central1"
  network = google_compute_network.vpc_network.name
}

resource "google_compute_router_nat" "main_nat" {
  name                               = "main-nat"
  router                            = google_compute_router.main_router.name
  region                            = "us-central1"
  nat_ip_allocate_option            = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat = "ALL_SUBNETWORKS_ALL_IP_RANGES"

  # BUG 8: No logging enabled for NAT
  log_config {
    enable = false
    filter = "ERRORS_ONLY"
  }
}''',

            'variables.tf': '''variable "project_id" {
  description = "The GCP project ID"
  type        = string
}

variable "region" {
  description = "The GCP region"
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}''',

            'outputs.tf': '''output "network_name" {
  description = "Name of the VPC network"
  value       = google_compute_network.vpc_network.name
}

output "network_self_link" {
  description = "Self link of the VPC network"
  value       = google_compute_network.vpc_network.self_link
}'''
        }

        # Define exactly 8 vulnerabilities for Terraform
        self.vulnerabilities = [
            {"id": 1, "title": "SSH Open to Internet", "file": "firewall.tf", "fixed": False, "exploited": False},
            {"id": 2, "title": "Too Many Ports Exposed", "file": "firewall.tf", "fixed": False, "exploited": False},
            {"id": 3, "title": "All Internal Ports Open", "file": "firewall.tf", "fixed": False, "exploited": False},
            {"id": 4, "title": "Disk Encryption Disabled", "file": "compute.tf", "fixed": False, "exploited": False},
            {"id": 5, "title": "Hardcoded SSH Keys", "file": "compute.tf", "fixed": False, "exploited": False},
            {"id": 6, "title": "Default Service Account", "file": "compute.tf", "fixed": False, "exploited": False},
            {"id": 7, "title": "Private Google Access Disabled", "file": "networking.tf", "fixed": False, "exploited": False},
            {"id": 8, "title": "NAT Logging Disabled", "file": "networking.tf", "fixed": False, "exploited": False}
        ]
        self.total_bugs = 8

    def _generate_kubernetes_content(self):
        """Generate Kubernetes files with exactly 8 bugs for fast loading"""
        self.files = {
            'deployment.yaml': '''apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: default
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web-container
        image: nginx:latest  # BUG 1: Using latest tag instead of specific version
        ports:
        - containerPort: 80
        securityContext:
          runAsUser: 0  # BUG 2: Running as root user
          privileged: true  # BUG 3: Privileged container
        env:
        - name: DB_PASSWORD
          value: "admin123"  # BUG 4: Hardcoded password in environment
        resources:
          # BUG 5: No resource limits specified
          requests:
            memory: "64Mi"
            cpu: "250m"''',

            'service.yaml': '''apiVersion: v1
kind: Service
metadata:
  name: web-service
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 80
    protocol: TCP
  - port: 22  # BUG 6: SSH port exposed via LoadBalancer
    targetPort: 22
    protocol: TCP
  selector:
    app: web-app''',

            'configmap.yaml': '''apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  database_url: "postgresql://admin:password123@db:5432/app"  # BUG 7: Credentials in ConfigMap
  api_key: "sk-1234567890abcdef"
  debug_mode: "true"''',

            'rbac.yaml': '''apiVersion: v1
kind: ServiceAccount
metadata:
  name: web-app-sa
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: web-app-role
rules:
- apiGroups: ["*"]  # BUG 8: Overly broad RBAC permissions
  resources: ["*"]
  verbs: ["*"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: web-app-binding
subjects:
- kind: ServiceAccount
  name: web-app-sa
  namespace: default
roleRef:
  kind: ClusterRole
  name: web-app-role
  apiGroup: rbac.authorization.k8s.io''',

            'helm/Chart.yaml': '''apiVersion: v2
name: web-app
description: A Helm chart for web application
type: application
version: 0.1.0
appVersion: "1.0"''',

            'helm/values.yaml': '''replicaCount: 3

image:
  repository: nginx
  tag: latest
  pullPolicy: IfNotPresent

service:
  type: LoadBalancer
  port: 80

resources: {}

nodeSelector: {}

tolerations: []

affinity: {}'''
        }

        # Define exactly 8 vulnerabilities for Kubernetes
        self.vulnerabilities = [
            {"id": 1, "title": "Latest Image Tag Used", "file": "deployment.yaml", "fixed": False, "exploited": False},
            {"id": 2, "title": "Running as Root User", "file": "deployment.yaml", "fixed": False, "exploited": False},
            {"id": 3, "title": "Privileged Container", "file": "deployment.yaml", "fixed": False, "exploited": False},
            {"id": 4, "title": "Hardcoded Password in Environment", "file": "deployment.yaml", "fixed": False, "exploited": False},
            {"id": 5, "title": "No Resource Limits", "file": "deployment.yaml", "fixed": False, "exploited": False},
            {"id": 6, "title": "SSH Port Exposed via LoadBalancer", "file": "service.yaml", "fixed": False, "exploited": False},
            {"id": 7, "title": "Credentials in ConfigMap", "file": "configmap.yaml", "fixed": False, "exploited": False},
            {"id": 8, "title": "Overly Broad RBAC Permissions", "file": "rbac.yaml", "fixed": False, "exploited": False}
        ]
        self.total_bugs = 8

def start_pvp_timer(room_id):
    """Start countdown timer for PvP room"""
    def timer_countdown():
        while room_id in pvp_rooms and pvp_rooms[room_id].game_started:
            room = pvp_rooms[room_id]
            if room.timer <= 0:
                # Game over - time's up
                end_game(room_id, 'timeout')
                break

            room.timer -= 1
            socketio.emit('timer_update', {
                'time_remaining': room.timer
            }, room=room_id)

            time.sleep(1)

    timer_thread = threading.Thread(target=timer_countdown)
    timer_thread.daemon = True
    timer_thread.start()
    pvp_timers[room_id] = timer_thread

def end_game(room_id, reason='completed'):
    """End the PvP game and determine winner"""
    if room_id not in pvp_rooms:
        return

    room = pvp_rooms[room_id]
    room.game_started = False

    # Determine winner
    if room.red_score > room.blue_score:
        winner = 'Red Team'
    elif room.blue_score > room.red_score:
        winner = 'Blue Team'
    else:
        winner = 'Draw'

    # Calculate game duration
    duration = time.time() - room.start_time if room.start_time else 0
    duration_str = f"{int(duration // 60)}:{int(duration % 60):02d}"

    socketio.emit('game_over', {
        'winner': winner,
        'reason': reason,
        'red_score': room.red_score,
        'blue_score': room.blue_score,
        'red_exploits': room.exploits_found,
        'blue_bugs_fixed': room.bugs_fixed,
        'duration': duration_str
    }, room=room_id)

# New PvP SocketIO Handlers
@socketio.on('create_room')
def handle_create_room():
    """Create a new PvP room"""
    import random
    import string
    room_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

    # Get technology from session
    technology = session.get('technology', 'terraform')

    # Create new room with technology
    pvp_rooms[room_id] = PvPRoom(room_id, technology)

    emit('room_created', {
        'success': True,
        'room_id': room_id,
        'technology': technology
    })

@socketio.on('join_room')
def handle_join_room(data):
    """Join a PvP room with team selection"""
    room_id = data.get('room_id')
    team = data.get('team')
    player_name = data.get('player_name', 'Anonymous')
    session_id = data.get('session_id', request.sid)

    if not room_id or not team:
        emit('join_error', {'message': 'Missing room ID or team'})
        return

    if not player_name.strip():
        emit('join_error', {'message': 'Player name is required'})
        return

    # Check if room exists
    if room_id not in pvp_rooms:
        emit('join_error', {'message': 'Room not found'})
        return

    room = pvp_rooms[room_id]

    # Try to add player to team with name and session
    if room.add_player(request.sid, team, player_name, session_id):
        join_room(room_id)

        emit('join_success', {
            'room_id': room_id,
            'team': team,
            'player_id': request.sid,
            'player_name': player_name,
            'session_id': session_id
        })

        # Update room status for all players
        emit('room_status', {
            'red_player': room.red_player,
            'blue_player': room.blue_player,
            'can_start': room.can_start_game()
        }, room=room_id)

        # Start game if both players joined
        if room.can_start_game() and not room.game_started:
            if room.start_game():
                print(f"Game started for room {room_id}")
                print(f"Files generated: {list(room.files.keys())}")
                print(f"Vulnerabilities: {len(room.vulnerabilities)}")

                # Send game data to both players
                emit('game_data', {
                    'files': room.files,
                    'vulnerabilities': room.vulnerabilities,
                    'total_bugs': room.total_bugs
                }, room=room_id)

                emit('game_started', {
                    'message': 'Game starting! Both teams ready.',
                    'timer': room.timer
                }, room=room_id)

                # Start timer
                start_pvp_timer(room_id)

                # Send game data to players
                emit('game_data', {
                    'files': room.files,
                    'vulnerabilities': room.vulnerabilities,
                    'total_bugs': room.total_bugs
                }, room=room_id)

                # Start timer
                start_pvp_timer(room_id)
    else:
        emit('join_error', {'message': f'{team.title()} team is already taken'})

@socketio.on('get_game_data')
def handle_get_game_data():
    """Get current game data for the room"""
    # Find room for this player
    player_room = None
    for room_id, room in pvp_rooms.items():
        if request.sid in room.players:
            player_room = room
            break

    if player_room:
        emit('game_data', {
            'files': player_room.files,
            'vulnerabilities': player_room.vulnerabilities,
            'total_bugs': player_room.total_bugs
        })

@socketio.on('opponent_message')
def handle_opponent_message(data):
    session_id = data.get('session_id') or session.get('session_id') or request.sid
    player_name = data.get('player_name', 'Anonymous')
    message = data.get('message', '').strip()

    if not session_id or not message:
        return

    # Find the room for this player
    player_room = None
    for rid, room in pvp_rooms.items():
        if session_id in room.players:
            player_room = room
            break

    if not player_room:
        return

    # Send message to the other player
    for player_id in player_room.players:
        if player_id != session_id:
            player_info = player_room.players[player_id]
            socketio.emit('opponent_message_received', {
                'message': message,
                'sender': player_name,
                'timestamp': time.time()
            }, room=player_info.get('socket_id', player_id))
            break

@socketio.on('submit_suggestion')
def handle_submit_suggestion(data):
    """Handle player suggestion with 3-try limitation and vector store validation"""
    suggestion = data.get('suggestion', '').strip()
    team = data.get('team')
    current_file = data.get('current_file', '')
    file_content = data.get('file_content', '')

    if not suggestion or not team:
        emit('suggestion_result', {
            'valid': False,
            'message': 'Invalid suggestion or team',
            'points': 0
        })
        return

    # Find room for this player using session_id
    session_id = data.get('session_id') or session.get('session_id') or request.sid
    player_name = data.get('player_name', 'Anonymous')

    if not session_id:
        emit('suggestion_result', {
            'valid': False,
            'message': 'Session not found',
            'tries_remaining': 3
        })
        return

    player_room = None
    room_id = None
    for rid, room in pvp_rooms.items():
        if session_id in room.players:
            player_room = room
            room_id = rid
            break

    if not player_room or not player_room.game_started:
        emit('suggestion_result', {
            'valid': False,
            'message': 'Game not active',
            'points': 0
        })
        return

    player = player_room.players[session_id]

    # Check tries remaining
    if player['tries_remaining'] <= 0:
        emit('suggestion_result', {
            'valid': False,
            'message': 'No tries remaining!',
            'points': 0
        })
        return

    # Enhanced context for validation
    context = f"File: {current_file}\nContent preview: {file_content[:200]}..."

    try:
        # Get the appropriate generator based on technology selection
        generator = get_infrastructure_generator()

        # Enhanced validation with context-aware AI and current file
        validation_result = generator.validate_suggestion_with_vector_store(
            suggestion, team, context, current_file
        )

        is_valid = validation_result.get('valid', False)
        points = validation_result.get('points', 0)
        feedback = validation_result.get('feedback', 'No feedback available')

        # Enhanced quality filtering with better guidance
        if is_valid:
            # Check for minimum quality thresholds
            if len(suggestion.split()) < 4:
                is_valid = False
                points = 0
                feedback = f"💬 **Be more specific!** Describe the security issue in detail.\n{generator.get_context_specific_guidance(team, current_file) if hasattr(generator, 'get_context_specific_guidance') else ''}"
            elif not any(word in suggestion.lower() for word in ['security', 'vulnerability', 'attack', 'defense', 'firewall', 'ssh', 'port', 'encrypt', 'access', 'permission', 'rule']):
                # Require security-related terms
                is_valid = False
                points = 0
                feedback = f"🔒 **Focus on security!** Your suggestion must address cybersecurity aspects.\n{generator.get_context_specific_guidance(team, current_file) if hasattr(generator, 'get_context_specific_guidance') else ''}"

        # Update tries if suggestion is invalid
        if not is_valid:
            player['tries_remaining'] -= 1
            if team == 'red':
                player_room.red_tries[session_id] = player['tries_remaining']
            else:
                player_room.blue_tries[session_id] = player['tries_remaining']

        # Update scores and counters for valid suggestions
        if is_valid and points > 0:
            player['score'] += points

            if team == 'red':
                player_room.red_score += points
                player_room.exploits_found += 1

                # Mark vulnerability as exploited
                for vuln in player_room.vulnerabilities:
                    if not vuln.get('exploited', False):
                        vuln['exploited'] = True
                        break

            else:  # blue team
                player_room.blue_score += points
                player_room.bugs_fixed += 1

                # Mark vulnerability as fixed
                for vuln in player_room.vulnerabilities:
                    if not vuln.get('fixed', False):
                        vuln['fixed'] = True
                        break

        # Enhanced AI assistant response with strategic guidance
        ai_response_message = feedback
        if not is_valid and hasattr(generator, 'get_context_specific_guidance'):
            # Add strategic guidance for failed attempts
            guidance = generator.get_context_specific_guidance(team, current_file)
            if guidance and guidance not in feedback:
                ai_response_message += f"\n{guidance}"

        # Send result to player
        emit('suggestion_result', {
            'valid': is_valid,
            'points': points if is_valid else 0,
            'message': feedback,
            'tries_remaining': player['tries_remaining'],
            'similarity_score': validation_result.get('similarity_score', 0),
            'pattern_match': validation_result.get('pattern_match'),
            'file_context': current_file
        })

        # Send enhanced AI assistant response
        emit('ai_response', {
            'message': ai_response_message,
            'valid': is_valid,
            'points': points if is_valid else 0,
            'team': team,
            'similarity_score': validation_result.get('similarity_score', 0),
            'context': current_file,
            'timestamp': datetime.now().strftime('%H:%M:%S'),
            'tries_remaining': player['tries_remaining']
        })

        # Update all players in room with enhanced scores and status
        socketio.emit('score_update', {
            'red_score': player_room.red_score,
            'blue_score': player_room.blue_score,
            'red_exploits': player_room.exploits_found,
            'blue_bugs_fixed': player_room.bugs_fixed,
            'vulnerabilities': player_room.vulnerabilities,
            'last_action': f"{player_name} ({'Red' if team == 'red' else 'Blue'}) {'scored ' + str(points) + ' points!' if is_valid and points > 0 else 'attempted an action'}",
            'timestamp': datetime.now().strftime('%H:%M:%S')
        }, room=room_id)

        # Check if game should end (all vulnerabilities addressed or tries exhausted)
        all_tries_exhausted = all(p['tries_remaining'] <= 0 for p in player_room.players.values())
        all_vulns_addressed = all(v.get('fixed', False) or v.get('exploited', False) for v in player_room.vulnerabilities)

        if all_tries_exhausted or all_vulns_addressed:
            end_game(room_id, 'completed')

    except Exception as e:
        print(f"Error validating suggestion: {e}")
        # Fallback validation
        emit('suggestion_result', {
            'valid': False,
            'message': 'Error processing suggestion',
            'points': 0,
            'tries_remaining': player['tries_remaining']
        })

# Opponent chat handler
@socketio.on('opponentMessage')
def handle_opponent_message(data):
    room_id = data.get('roomId')
    emit('opponentMessage', data, room=room_id, include_self=False)

# Player typing indicator
@socketio.on('playerTyping')
def handle_player_typing(data):
    room_id = data.get('roomId')
    emit('playerTyping', data, room=room_id, include_self=False)

# Generate AI infrastructure handler
@socketio.on('generateInfrastructure')
def handle_generate_infrastructure(data):
    team = data.get('team')
    room_id = data.get('roomId')

    print(f"Generating AI infrastructure for team {team} in room {room_id}")

    try:
        # Get the appropriate generator based on technology selection
        generator = get_infrastructure_generator()

        # Generate infrastructure using AI
        if hasattr(generator, 'generate_infrastructure_scenario'):
            infrastructure_files = generator.generate_infrastructure_scenario(team)
        else:
            # Fallback for generators without scenario method
            infrastructure_files = generator.generate_kubernetes_infrastructure() if hasattr(generator, 'generate_kubernetes_infrastructure') else generator.generate_infrastructure()

        emit('infrastructureGenerated', {
            'files': infrastructure_files,
            'team': team,
            'timestamp': datetime.now().isoformat()
        })

        print(f"Successfully generated {len(infrastructure_files)} files for team {team}")

    except Exception as e:
        print(f"Error generating infrastructure: {e}")
        # Send fallback infrastructure
        fallback_files = {
            'main.tf': f'# {team.upper()} Team Infrastructure\n# AI generation failed, using fallback\nresource "google_compute_network" "main" {{\n  name = "vpc-{team}"\n}}',
            'variables.tf': f'# Variables for {team}\nvariable "project_id" {{\n  type = string\n}}',
            'outputs.tf': f'# Outputs for {team}\noutput "network_id" {{\n  value = google_compute_network.main.id\n}}'
        }

        emit('infrastructureGenerated', {
            'files': fallback_files,
            'team': team,
            'timestamp': datetime.now().isoformat()
        })

# AI chat handler
@socketio.on('aiChat')
def handle_ai_chat(data):
    room_id = data.get('roomId')
    player_id = data.get('playerId')
    team = data.get('team')
    message = data.get('message')

    try:
        # Generate intelligent AI response using Vertex AI
        if team == 'red':
            prompt = f"""You are a Red Team cybersecurity AI assistant helping find vulnerabilities.
            Player message: {message}

            Provide a helpful response about finding security vulnerabilities in Terraform infrastructure.
            Focus on realistic attack vectors and misconfigurations.
            Keep response under 100 words and be encouraging but not too specific.
            """
        else:
            prompt = f"""You are a Blue Team cybersecurity AI assistant helping defend infrastructure.
            Player message: {message}

            Provide a helpful response about securing Terraform infrastructure and fixing vulnerabilities.
            Focus on security best practices and defensive measures.
            Keep response under 100 words and be encouraging but not too specific.
            """

        ai_response = vertex_client.generate_text(prompt)

        # Fallback if AI generation fails
        if not ai_response or "Error:" in ai_response:
            if team == 'red':
                ai_response = f"🔴 **Red Team AI**: I can help you find vulnerabilities! Try looking for misconfigurations in the Terraform files. What specific area would you like to explore?"
            else:
                ai_response = f"🔵 **Blue Team AI**: I can help you defend and fix issues! Focus on security best practices and proper resource configurations. What do you need help with?"
        else:
            ai_response = f"{'🔴' if team == 'red' else '🔵'} **{team.title()} Team AI**: {ai_response}"

    except Exception as e:
        print(f"Error generating AI response: {e}")
        if team == 'red':
            ai_response = f"🔴 **Red Team AI**: I can help you find vulnerabilities! Try looking for misconfigurations in the Terraform files."
        else:
            ai_response = f"🔵 **Blue Team AI**: I can help you defend and fix issues! Focus on security best practices."

    emit('aiResponse', {
        'playerId': player_id,
        'message': ai_response,
        'timestamp': str(datetime.now())
    })

# AI suggestion handler
@socketio.on('aiSuggestion')
def handle_ai_suggestion(data):
    room_id = data.get('roomId')
    player_id = data.get('playerId')
    player_name = data.get('playerName')
    team = data.get('team')
    suggestion = data.get('suggestion')

    # AI-powered suggestion validation
    file_content = data.get('fileContent', '')

    try:
        # Get the appropriate generator based on technology selection
        generator = get_infrastructure_generator()

        # Use vector store for intelligent similarity-based validation
        current_file = data.get('currentFile', '')
        vector_validation = generator.validate_suggestion_with_vector_store(
            suggestion, team, f"{current_file} {file_content}"
        )

        if vector_validation["valid"]:
            points_awarded = vector_validation["points"]
            similarity_score = vector_validation["similarity_score"]
            feedback = vector_validation["feedback"]
            category = vector_validation.get("category", "security")

            if points_awarded >= 90:
                result_message = f"🎯 PERFECT! {feedback} +{points_awarded} points! (Similarity: {similarity_score}%)"
            elif points_awarded >= 80:
                result_message = f"🔥 EXCELLENT! {feedback} +{points_awarded} points! (Similarity: {similarity_score}%)"
            elif points_awarded >= 70:
                result_message = f"✅ GREAT! {feedback} +{points_awarded} points! (Similarity: {similarity_score}%)"
            else:
                result_message = f"✅ Good! {feedback} +{points_awarded} points! (Similarity: {similarity_score}%)"

            # Log the successful match for learning
            print(f"Vector Store Match - Team: {team}, Category: {category}, Score: {similarity_score}%, Points: {points_awarded}")

        else:
            # Fallback to AI validation if vector store doesn't find matches
            print(f"Vector store validation failed for {team} team: {vector_validation['reason']}")

            ai_validation = generator.validate_fix_suggestion(
                file_content, suggestion, team
            )

            points_awarded = max(1, ai_validation.get('score', 3))  # Minimum 1 point for effort
            feedback = vector_validation["feedback"]
            result_message = f"💡 {feedback} +{points_awarded} points! (Try to be more specific about security vulnerabilities)"

    except Exception as e:
        print(f"Error validating suggestion: {e}")
        # Fallback validation
        points_awarded = 10 if len(suggestion) > 20 else 5
        is_correct = len(suggestion) > 10
        result_message = f"{'✅' if is_correct else '❌'} Suggestion evaluated! +{points_awarded} points!"

    # Update player score in room
    if room_id in rooms:
        room = rooms[room_id]
        for pid, player_info in room['players'].items():
            if player_info['name'] == player_name:
                player_info['score'] += points_awarded
                break

    emit('suggestionResult', {
        'playerId': player_id,
        'message': result_message,
        'points': points_awarded,
        'isCorrect': is_correct,
        'timestamp': str(datetime.now())
    })

@socketio.on('chatMessage')
def handle_chat_message(data):
    room_id = data.get('roomId')
    message = data.get('message')
    player_name = data.get('playerName')
    team = data.get('team')

    # Check if message is a bug suggestion
    if message.startswith('/suggest'):
        # Process bug suggestion through AI
        suggestion = message.replace('/suggest', '').strip()

        # Simple scoring system - award points for valid suggestions
        points_awarded = 10  # Base points for suggestions

        emit('chatMessage', {
            'type': 'suggestion',
            'player': player_name,
            'team': team,
            'message': suggestion,
            'points': points_awarded,
            'timestamp': str(datetime.now())
        }, room=room_id)

        emit('scoreUpdate', {
            'team': team,
            'points': points_awarded
        }, room=room_id)
    else:
        # Regular chat message
        emit('chatMessage', {
            'type': 'chat',
            'player': player_name,
            'team': team,
            'message': message,
            'timestamp': str(datetime.now())
        }, room=room_id)

# Vector store statistics endpoint
@app.route('/api/vector-store-stats')
def get_vector_store_stats():
    """Get statistics about the vulnerability vector store"""
    try:
        # Get the appropriate generator based on technology selection
        generator = get_infrastructure_generator()
        stats = generator.get_vector_store_stats()
        return jsonify({
            "success": True,
            "stats": stats
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# Disconnect handler for PvP
@socketio.on('disconnect')
def handle_pvp_disconnect():
    """Handle player disconnection in PvP mode"""
    # Find and remove player from any room
    for room_id, room in list(pvp_rooms.items()):
        if request.sid in room.players:
            # Remove player
            if room.red_player == request.sid:
                room.red_player = None
            elif room.blue_player == request.sid:
                room.blue_player = None

            del room.players[request.sid]
            leave_room(room_id)

            # Notify remaining players
            emit('player_disconnected', {
                'message': 'Opponent disconnected'
            }, room=room_id)

            # Clean up empty rooms
            if len(room.players) == 0:
                if room_id in pvp_timers:
                    del pvp_timers[room_id]
                del pvp_rooms[room_id]

            break

if __name__ == '__main__':
    print("Starting Infra Wars server...")
    print("Available modes:")
    print("- AI vs AI Educational: http://localhost:5001/ai_vs_ai")
    print("- Player vs AI: http://localhost:5001/player_vs_ai")
    print("- Player vs Player: http://localhost:5001/pvp_mode")
    socketio.run(app, debug=True, port=5001)
