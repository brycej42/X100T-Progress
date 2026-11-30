# SPDX-License-Identifier: GPL-2.0-or-later
"""Milestone 20: independent architectural memory-effect census and closed-world provenance audit.

This package decodes ARM memory effects directly from instruction ENCODING FIELDS, independent of
Capstone's operand array, so the M20 census can be differentially reconciled with the M19 census.
No camera. Offline static analysis only.
"""
