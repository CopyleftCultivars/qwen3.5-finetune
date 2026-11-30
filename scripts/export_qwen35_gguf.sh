#!/usr/bin/env bash
# Convert a merged Qwen3.5 model directory to GGUF for llama.cpp / Ollama, then check the file loads.
#
#   LLAMA_CPP_DIR=~/llama.cpp ./scripts/export_qwen35_gguf.sh outputs/qwen35-recipe-v6-merged
#
# Env: LLAMA_CPP_DIR (required, a built llama.cpp checkout), GGUF_QUANT (default Q8_0; BF16, F16, Q8_0
# convert directly, anything else such as Q4_K_M goes through llama-quantize), GGUF_OUTPUT (default
# outputs/<model dir name>-<quant>.gguf), PYTHON (default python3, needs llama.cpp's requirements),
# LOAD_CHECK_NGL (GPU layers for the load check, default 0 = CPU).
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODEL_DIR="${1:?usage: export_qwen35_gguf.sh <merged model dir>}"
LLAMA_CPP_DIR="${LLAMA_CPP_DIR:?Set LLAMA_CPP_DIR to a built llama.cpp checkout}"
QUANT="${GGUF_QUANT:-Q8_0}"
PYTHON="${PYTHON:-python3}"
OUTPUT="${GGUF_OUTPUT:-${PROJECT_ROOT}/outputs/$(basename "${MODEL_DIR}")-${QUANT}.gguf}"
BIN="${LLAMA_CPP_DIR}/build/bin"

if [[ ! -f "${MODEL_DIR}/config.json" ]]; then
    printf 'Merged model directory is missing config.json: %s\n' "${MODEL_DIR}" >&2
    exit 1
fi
if [[ -e "${OUTPUT}" ]]; then
    printf 'Output already exists: %s\nSet GGUF_OUTPUT to a fresh path.\n' "${OUTPUT}" >&2
    exit 1
fi
mkdir -p "$(dirname "${OUTPUT}")"

# Models merged before the fix in merge_qwen35_lora_for_cactus.py still declare the base model's MTP layer.
"${PYTHON}" "${PROJECT_ROOT}/scripts/fix_mtp_config.py" "${MODEL_DIR}"

case "${QUANT}" in
    BF16|F16|Q8_0)
        "${PYTHON}" "${LLAMA_CPP_DIR}/convert_hf_to_gguf.py" "${MODEL_DIR}" \
            --outtype "${QUANT,,}" --outfile "${OUTPUT}"
        ;;
    *)
        INTERMEDIATE="${OUTPUT%.gguf}.bf16-tmp.gguf"
        "${PYTHON}" "${LLAMA_CPP_DIR}/convert_hf_to_gguf.py" "${MODEL_DIR}" \
            --outtype bf16 --outfile "${INTERMEDIATE}"
        "${BIN}/llama-quantize" "${INTERMEDIATE}" "${OUTPUT}" "${QUANT}"
        rm -f "${INTERMEDIATE}"
        ;;
esac

# Load check: the MTP mismatch only shows up when llama.cpp loads the file, not at conversion time.
RUNNER="${BIN}/llama-completion"
[[ -x "${RUNNER}" ]] || RUNNER="${BIN}/llama-cli"
printf 'Load check with %s\n' "$(basename "${RUNNER}")"
if ! REPLY="$("${RUNNER}" -m "${OUTPUT}" -ngl "${LOAD_CHECK_NGL:-0}" -no-cnv --temp 0 -n 24 \
        -p "Bokashi is" 2>/dev/null)" || [[ -z "${REPLY// /}" ]]; then
    printf 'Load check FAILED for %s\n' "${OUTPUT}" >&2
    exit 1
fi
printf '%s\n\nWrote %s (%s)\n' "${REPLY}" "${OUTPUT}" "$(du -h "${OUTPUT}" | cut -f1)"
