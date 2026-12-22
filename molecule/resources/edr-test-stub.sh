# A stand-in for Microsoft's mde_linux_edr_diy.sh in the Molecule containers. Like the real script
# it has no interpreter line of its own, so it only runs when the role starts it with bash. It
# records that it ran, as whom, and from where.
printf '%s\n' "user=$(id -un)" "cwd=$(pwd)" "shell=${BASH_VERSION:+bash}" > /var/tmp/mde-detection-test-ran
echo "Completed Successfully"
