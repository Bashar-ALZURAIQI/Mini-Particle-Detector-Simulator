"""Session-owned temporary exports, created only on request."""

import mimetypes
import tempfile
from pathlib import Path
from zipfile import BadZipFile

import streamlit as st

from .exporter import Experiment
from .reproducibility import ROOT, prepare, save_locally


def _prepare(run):
    ROOT.parent.mkdir(parents=True, exist_ok=True)
    work = tempfile.TemporaryDirectory(prefix=".downloads-", dir=ROOT.parent)
    try:
        path = prepare(run, Path(work.name))
        return run.identity.experiment_id, work, path
    except Exception:
        work.cleanup()
        raise


def export_controls(run: Experiment):
    identity = run.identity
    kind = identity.experiment_type
    uid = identity.experiment_id
    slot = f"prepared_{kind}_{identity.source}"
    item = st.session_state.get(slot)
    if item and item[0] != uid:
        del st.session_state[slot]
        item = None
    with st.container(border=True):
        st.subheader(f"{kind.capitalize()} export")
        st.caption(f"Run ID · {uid}")
        if identity.completed_utc:
            st.caption(f"Completed {identity.completed_utc} · Schema {identity.schema_version}")
        else:
            st.caption("Historical benchmark · Only the start timestamp was recorded.")
        if kind == "simulation":
            st.caption("Both CSVs contain every row. A million readings can take tens of MB. "
                       "Browser downloads use memory. Save locally if downloads are limited.")
        first, second = st.columns(2)
        build = first.button("Prepare downloads", key=f"build_{uid}", type="primary",
                             icon=":material/archive:", width="stretch")
        save = second.button("Save Locally", key=f"save_{uid}", icon=":material/folder:",
                             width="stretch")
        try:
            if (build or save) and not item:
                with st.spinner("Writing data, rendering figures and checking SHA-256 digests…"):
                    item = _prepare(run)
                    st.session_state[slot] = item
            if save:
                with st.spinner("Verifying and saving a separate local copy…"):
                    saved = save_locally(item[2], ROOT)
                st.success(f"Saved under results/experiments/{saved.name}")
            elif build:
                st.success("Verified package ready for download.")
        except FileExistsError:
            st.warning("Already saved. The existing experiment directory was left unchanged.")
        except (OSError, ValueError, TypeError, RuntimeError, BadZipFile, KeyError):
            st.error("Export failed. Check the completed data, available disk space and folder "
                     "permissions. No new experiment was published.")
        if not item:
            return
        archive = item[2]
        if not archive.is_file():
            del st.session_state[slot]
            st.warning("Temporary files are unavailable. Prepare downloads again.")
            return
        st.download_button(
            f"Download complete ZIP ({archive.stat().st_size / 1024**2:.2f} MiB)",
            archive.read_bytes, file_name=f"{kind}-{uid}.zip", mime="application/zip",
            on_click="ignore", key=f"zip_{uid}", icon=":material/download:",
        )
        names = sorted(p.name for p in archive.parent.iterdir() if p != archive)
        name = st.selectbox("Individual file", names, key=f"file_{uid}")
        st.download_button("Download selected file", (archive.parent / name).read_bytes,
                           file_name=name, mime=mimetypes.guess_type(name)[0] or "application/octet-stream",
                           on_click="ignore", key=f"individual_{uid}_{name}")
