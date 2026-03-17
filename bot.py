import discord
from discord import app_commands
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
INSTANCE_ID = os.getenv("INSTANCE_ID")
ROLE_NAME = os.getenv("AUTHORIZED_ROLE")
REGION = os.getenv("AWS_REGION")
ALLOWED_CHANNEL_ID = int(os.getenv("ALLOWED_CHANNEL_ID"))

ec2 = boto3.client(
    "ec2",
    region_name=REGION
)

intents = discord.Intents.default()
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)


def has_role(user):
    return any(role.name == ROLE_NAME for role in user.roles)

def is_allowed_channel(interaction):
    return interaction.channel_id == ALLOWED_CHANNEL_ID

@tree.command(name="server-status", description="Check the status of the EC2 server")
async def server_status(interaction: discord.Interaction):


    if not is_allowed_channel(interaction):
        await interaction.response.send_message(
            "This command can only be used in the designated channel.",
            ephemeral=True
        )
        return
    
    if not has_role(interaction.user):
        await interaction.response.send_message(
            "You do not have permission.",
            ephemeral=True
        )
        return

    response = ec2.describe_instances(InstanceIds=[INSTANCE_ID])
    state = response["Reservations"][0]["Instances"][0]["State"]["Name"]

    await interaction.response.send_message(
        f"Server status: {state}",
        ephemeral=False
    )

@tree.command(name="start-server", description="Start the EC2 server")
async def start_server(interaction: discord.Interaction):

    if not is_allowed_channel(interaction):
        await interaction.response.send_message(
            "This command can only be used in the designated channel.",
            ephemeral=True
        )
        return
    
    if not has_role(interaction.user):
        await interaction.response.send_message(
            "You do not have permission.",
            ephemeral=True
        )
        return
    
    # Check if the server is already running
    response = ec2.describe_instances(InstanceIds=[INSTANCE_ID])
    state = response["Reservations"][0]["Instances"][0]["State"]["Name"]
    
    # If the server is already running, inform the user and do not attempt to start it again
    if state == "running":
        await interaction.response.send_message(
            "Server is already running.",
            ephemeral=True
        )
        return
    

    ec2.start_instances(InstanceIds=[INSTANCE_ID])

    await interaction.response.send_message(
        "Server starting...",
        ephemeral=False
    )


@tree.command(name="stop-server", description="Stop the EC2 server")
async def stop_server(interaction: discord.Interaction):

    if not is_allowed_channel(interaction):
        await interaction.response.send_message(
            "This command can only be used in the designated channel.",
            ephemeral=True
        )
        return
    
    if not has_role(interaction.user):
        await interaction.response.send_message(
            "You do not have permission.",
            ephemeral=True
        )
        return

    # Check if the server is already stopped
    response = ec2.describe_instances(InstanceIds=[INSTANCE_ID])
    state = response["Reservations"][0]["Instances"][0]["State"]["Name"]
    
    # If the server is already stopped, inform the user and do not attempt to stop it again
    if state == "stopped":
        await interaction.response.send_message(
            "Server is already stopped.",
            ephemeral=True
        )
        return

    ec2.stop_instances(InstanceIds=[INSTANCE_ID])

    await interaction.response.send_message(
        "Server stopping...",
        ephemeral=False
    )


@bot.event
async def on_ready():
    await tree.sync()
    print(f"Logged in as {bot.user}")


bot.run(TOKEN)