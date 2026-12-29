namespace Gehena.World;

/// <summary>
/// Saída para um jogador. O mundo só conhece esta interface; TLS sobre TCP é um detalhe
/// que pode ser trocado sem mexer nas regras.
/// </summary>
public interface IConnection
{
    /// <summary>
    /// Entrega um quadro para envio, sem esperar a rede. O array vem do ArrayPool e passa a ser da conexão,
    /// que o devolve. Se o jogador não dá conta de receber, a conexão é encerrada.
    /// </summary>
    void Send(byte[] pooled, int length);

    /// <summary>Envia o que já está na fila e encerra.</summary>
    void Close(string reason);
}
