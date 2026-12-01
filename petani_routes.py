from flask import Blueprint, request
from flask_cors import CORS
from werkzeug.exceptions import BadRequest

from app.repositories.petani_repo import PetaniRepository
from app.schemas.petani_schema import PetaniSchema
from app.services.petani_service import PetaniService
from app.utils.response_helper import error_response, fail_response, success_response

petani_bp = Blueprint('petani', __name__, url_prefix='/api/v1/petani')
CORS(petani_bp)
service = PetaniService(PetaniRepository())


@petani_bp.route('', methods=['GET'])
def get_all_petani():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    search = request.args.get('search', '', type=str)
    data, meta = service.list_petani(page, per_page, search)
    return success_response(data=data, pagination=meta)


@petani_bp.route('/<int:petani_id>', methods=['GET'])
def get_petani_by_id(petani_id):
    data, err, code = service.detail_petani(petani_id)
    if code == 404:
        return fail_response({"id": err}, 404)
    return success_response(data=data)


@petani_bp.route('', methods=['POST'])
def create_petani():
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = PetaniSchema().load(raw_data)

    data, msg_or_err, code = service.tambah_petani(validated_data)
    if code in (400, 404):
        return fail_response(msg_or_err, code)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=201)


@petani_bp.route('/<int:petani_id>', methods=['PUT'])
def update_petani(petani_id):
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)
    raw_data = request.get_json()
    if not isinstance(raw_data, dict):
        raise BadRequest("Permintaan tidak valid atau format JSON rusak")

    validated_data = PetaniSchema().load(raw_data)

    data, msg_or_err, code = service.ubah_petani(petani_id, validated_data)
    if code == 404:
        return fail_response({"id": msg_or_err}, 404)
    if code == 500:
        return error_response(msg_or_err, 500)
    return success_response(data=data, message=msg_or_err, code=200)


@petani_bp.route('/<int:petani_id>', methods=['DELETE'])
def delete_petani(petani_id):
    msg, code = service.hapus_petani(petani_id)
    if code == 404:
        return fail_response({"id": msg}, 404)
    if code == 500:
        return error_response(msg, 500)
    return success_response(message=msg, code=200)
