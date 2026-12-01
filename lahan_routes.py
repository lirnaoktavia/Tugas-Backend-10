from flask import Blueprint, request
from flask_cors import CORS
from werkzeug.exceptions import BadRequest

from app.repositories.lahan_repo import LahanRepository
from app.schemas.lahan_schema import LahanSchema
from app.schemas.pertanian_schema import TransaksiLahanLengkapSchema
from app.services.lahan_service import LahanService
from app.utils.response_helper import error_response, fail_response, success_response

lahan_bp = Blueprint('lahan', __name__, url_prefix='/api/v1/lahan')
CORS(lahan_bp)
service = LahanService(LahanRepository())


@lahan_bp.route('', methods=['GET'])
def get_all_lahan():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    search = request.args.get('search', '', type=str)
    petani_id = request.args.get('petani_id', None, type=int)
    data, meta = service.list_lahan(page, per_page, search, petani_id)
    return success_response(data=data, pagination=meta)


@lahan_bp.route('/<int:lahan_id>', methods=['GET'])
def get_lahan_by_id(lahan_id):
    data, err, code = service.detail_lahan(lahan_id)
    if code == 404:
        return fail_response({"id": err}, 404)
    return success_response(data=data)


@lahan_bp.route('', methods=['POST'])
def create_lahan():
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = LahanSchema().load(raw_data)

    data, msg_or_err, code = service.tambah_lahan(validated_data)
    if code in (400, 404):
        return fail_response(msg_or_err, code)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=201)


@lahan_bp.route('/transaksi-lengkap', methods=['POST'])
def create_transaksi_lengkap():
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = TransaksiLahanLengkapSchema().load(raw_data)

    data, msg_or_err, code = service.tambah_transaksi_lengkap(validated_data)
    if code in (400, 404):
        return fail_response(msg_or_err, code)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=201)


@lahan_bp.route('/<int:lahan_id>', methods=['PUT'])
def update_lahan(lahan_id):
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = LahanSchema().load(raw_data)

    data, msg_or_err, code = service.ubah_lahan(lahan_id, validated_data)
    if code == 404:
        return fail_response({"id": msg_or_err}, 404)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=200)


@lahan_bp.route('/<int:lahan_id>', methods=['DELETE'])
def delete_lahan(lahan_id):
    msg, code = service.hapus_lahan(lahan_id)
    if code == 404:
        return fail_response({"id": msg}, 404)
    if code == 500:
        return error_response(msg, 500)
    return success_response(message=msg, code=200)
