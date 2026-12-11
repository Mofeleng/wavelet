# Wavelet

**A modular, end-to-end voice AI framework for Python.**

Wavelet is an extensible voice AI framework designed to simplify the development of real-time, AI-powered voice applications.

It provides a modular pipeline that orchestrates speech-to-text (STT), AI agent processing, text-to-speech (TTS), and telephony transport into a unified voice interaction system.

Rather than locking developers into a single provider or agent implementation, Wavelet uses an extensible architecture that allows individual components to be replaced or extended independently.

## Features

- **Modular architecture:** Independently configurable STT, TTS, agent, and transport components.
- **Provider flexibility:** Integrate different AI and telephony providers through a consistent interface.
- **Custom AI agents:** Bring your own agent implementation using LangChain's `Runnable` interface.
- **Extensible plugin system:** Implement custom providers without modifying the core pipeline.
- **Unified orchestration:** Coordinate the complete voice interaction lifecycle through a single pipeline.

## Architecture

Wavelet separates its core orchestration logic from provider-specific implementations.

Each component is defined by an abstract base class (ABC), establishing a common interface that provider implementations must follow.

### Project Structure

```text
root/
├── wavelet/
│   ├── models/
│   │   ├── base_stt_service.py
│   │   ├── base_tts_service.py
│   │   ├── base_agent_service.py
│   │   └── base_transport_service.py
│   │
│   ├── plugins/
│   │   ├── stt/
│   │   │   └── deepgram.py
│   │   ├── tts/
│   │   │   └── deepgram.py
│   │   ├── agent/
│   │   │   └── voice_agent.py
│   │   └── transport/
│   │       └── twilio.py
│   │
│   ├── pipeline.py
│   └── __init__.py
│
├── pyproject.toml
└── README.md
```

### Core Components

| Component | Responsibility |
|---|---|
| `models/` | Defines abstract interfaces for each pipeline component. |
| `plugins/` | Contains provider-specific implementations of the abstract interfaces. |
| `pipeline.py` | Orchestrates the components and manages the voice interaction lifecycle. |

### Pipeline Components

**1. Speech-to-Text (STT)**

Converts incoming audio into text. Implementations are responsible for integrating speech recognition providers.

**2. Agent**

Processes recognized speech and generates an appropriate response. Wavelet accepts a custom agent built around a LangChain `Runnable`, allowing developers to bring their own chains, graphs, or other compatible implementations.

**3. Text-to-Speech (TTS)**

Converts the agent's generated response into audio for delivery to the caller.

**4. Transport**

Handles the communication layer between the application and the caller, managing audio input and output through the selected transport provider.

## Installation

Wavelet can be installed using [uv](https://docs.astral.sh/uv/):

```bash
uv add wavelet
```

## Quick Start

The `WaveletVoicePipeline` class is the main entry point of the framework.

Import the pipeline and the required plugins:

```python
from wavelet import WaveletVoicePipeline

from wavelet.plugins.stt import DeepgramSTT
from wavelet.plugins.tts import DeepgramTTS
from wavelet.plugins.transport import TwilioTransport
from wavelet.plugins.agent import VoiceAgent
```

### 1. Configure your components

Initialize each component with its required configuration and credentials.

```python
stt = DeepgramSTT(
    api_key="YOUR_DEEPGRAM_API_KEY"
)

tts = DeepgramTTS(
    api_key="YOUR_DEEPGRAM_API_KEY"
)

transport = TwilioTransport(
    # Your transport configuration
)

agent = VoiceAgent(
    graph=your_runnable_graph
)
```

### 2. Build your voice pipeline

Pass the configured components into `WaveletVoicePipeline`.

```python
pipeline = WaveletVoicePipeline(
    stt=stt,
    tts=tts,
    agent=agent,
    transport=transport
)
```

The pipeline brings these components together to handle the voice interaction lifecycle.

> **Note:** The examples above illustrate the intended integration pattern. Refer to the individual plugin implementations for their exact constructor parameters and configuration requirements.

## Building a Custom Agent

Wavelet does not prescribe how your AI agent should be implemented.

Instead, it accepts a LangChain `Runnable`, giving developers the flexibility to build their own conversational logic using LangChain, LangGraph, or compatible implementations.

For example, you can create a conversational agent using LangGraph:

```python
from langgraph.graph import StateGraph

# Define your graph and its nodes
builder = StateGraph(YourAgentState)

# Add nodes and edges
# ...

graph = builder.compile()
```

Pass the compiled graph to Wavelet's `VoiceAgent` plugin:

```python
agent = VoiceAgent(
    graph=graph
)
```

This separation allows the agent's business logic to evolve independently of the voice infrastructure.

## Extending Wavelet

Wavelet is designed to be extended.

Developers can implement additional providers by extending the corresponding abstract base class in `wavelet.models`.

For example, implementing a new STT provider involves:

1. Creating a new module under `wavelet/plugins/stt/`.
2. Extending `BaseSTTService`.
3. Implementing the required abstract methods.
4. Exposing the implementation through the relevant plugin package.

Conceptually:

```python
from wavelet.models import BaseSTTService


class CustomSTT(BaseSTTService):

    # Implement the required interface methods
    ...
```

The same approach applies to TTS, agents, and transport providers.

Custom implementations can then be supplied to `WaveletVoicePipeline` without changing its core orchestration logic.

## Available Plugins

Wavelet currently includes the following implementations:

| Component | Provider | Implementation |
|---|---|---|
| STT | Deepgram | `DeepgramSTT` |
| TTS | Deepgram | `DeepgramTTS` |
| Agent | Custom Runnable | `VoiceAgent` |
| Transport | Twilio | `TwilioTransport` |

More integrations can be added as the framework evolves.

## Design Philosophy

Wavelet is built around three core principles:

- **Separation of concerns:** Provider integrations, agent logic, and pipeline orchestration remain independent.
- **Interchangeability:** Components should be replaceable without requiring changes to the core pipeline.
- **Extensibility:** Developers should be able to introduce new providers and custom implementations through well-defined interfaces.

The goal is to provide the infrastructure for building voice AI applications without dictating how their underlying intelligence must work.

## Roadmap

Planned areas of development include:

- Additional STT and TTS provider integrations.
- Support for additional telephony and real-time audio transports.
- Improved streaming and asynchronous pipeline orchestration.
- Expanded documentation and implementation examples.
- Testing utilities for custom plugins and pipeline components.

## Contributing

Contributions are welcome.

Whether you're interested in implementing a new provider, improving the pipeline, fixing bugs, or expanding documentation, contributions are appreciated.

Before submitting a pull request:

1. Check existing issues and discussions.
2. Keep implementations consistent with the existing abstract interfaces.
3. Include tests for new functionality.
4. Document new configuration options and integrations.

## License

[Specify your license here.]

---

**Wavelet** — Building modular voice AI infrastructure.