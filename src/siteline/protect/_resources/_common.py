"""What Protect's resources share: how bodies are sent."""

from clientx import DumpOptions

# A body built from a model: only the fields set.
SEND_SET: DumpOptions = {"exclude_unset": True}
# A body built from keyword arguments: those not given are left out.
SEND_GIVEN: DumpOptions = {"exclude_none": True}
