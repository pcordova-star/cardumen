"""
Cardumen · API del Estudio de producto
"""

from flask import jsonify, request

from . import estudio_bp
from ..services.estudio_producto import create_estudio, get_estudio, list_estudios


@estudio_bp.route('/create', methods=['POST'])
def crear():
    try:
        data = create_estudio(request.get_json(silent=True) or {})
        return jsonify({'success': True, 'data': {'id': data['id']}})
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@estudio_bp.route('/list', methods=['GET'])
def listar():
    return jsonify({'success': True, 'data': list_estudios()})


@estudio_bp.route('/<estudio_id>', methods=['GET'])
def obtener(estudio_id):
    data = get_estudio(estudio_id)
    if not data:
        return jsonify({'success': False, 'error': 'Estudio no encontrado'}), 404
    return jsonify({'success': True, 'data': data})
