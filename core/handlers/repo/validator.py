import toml
from pathlib import Path

class Validator:
    def __init__(self, context, system_utils, exception_handler):
        self.context = context
        self.system_utils = system_utils
        self.exception_handler = exception_handler

        self.last_error = None
        
    def _fail(self, message):
        self.last_error = message
        return False

    def validate_predefined_data(self, manifest_data):
        predefined_temp_path = manifest_data["predefined_variables"]["win"]["temp_dir"] if self.system_utils.is_windows() else manifest_data["predefined_variables"]["linux"]["temp_dir"]
        predefined_install_path = manifest_data["predefined_variables"]["win"]["install_dir"] if self.system_utils.is_windows() else manifest_data["predefined_variables"]["linux"]["install_dir"]

        if "predefined_variables" not in manifest_data:
            return self._fail(self.exception_handler.exception_missing_required_fields(["predefined_variables"]))
        else:
            if manifest_data["predefined_variables"]["custom_paths"] == "true":
                if not predefined_temp_path or not predefined_install_path:
                    return self._fail(self.exception_handler.exception_missing_required_fields(["predefined_variables.win.temp_dir", "predefined_variables.win.install_dir"] if self.system_utils.is_windows() else ["predefined_variables.linux.temp_dir", "predefined_variables.linux.install_dir"]))
                if not Path(predefined_temp_path).resolve() or not Path(predefined_install_path).resolve():
                    return self._fail(self.exception_handler.exception_invalid_predefined_paths())


    def validate(self, manifest_content):
        #with open(manifest_content, 'r') as f:
        #    manifest_data = toml.load(f)

        # For testing purposes, we will load the example.forgeman file instead of the fetched manifest content
        with open("models/example.forgeman", 'r') as f:
            manifest_data = toml.load(f)

        # Validate required fields
        if ["meta", "repository", "release", "installation"] != list(manifest_data.keys()):
            missing_fields = [field for field in ["meta", "repository", "release", "installation"] if field not in manifest_data]
            return self._fail(self.exception_handler.exception_missing_required_fields(missing_fields))

        self.validate_predefined_data(manifest_data)
