import torch
from pytorch_lightning.cli import ArgsType

from data.lightning.sliding_window import SlidingWindowDataModule
from models.lightning.stpp import BaseSTPointProcess
from cli import MyLightningCLI
from utils import find_ckpt_path, increase_u_limit


def cli_main(args: ArgsType = None): 
    torch.set_float32_matmul_precision('medium') 
    cli = MyLightningCLI(
        BaseSTPointProcess, 
        SlidingWindowDataModule, 
        subclass_mode_model=True,  
        subclass_mode_data=True, 
        save_config_callback=None, 
        run=False, 
        args=args, 
    )
    return cli


if __name__ == '__main__':
    cli = cli_main()
    increase_u_limit()

    cli.trainer.logger.log_hyperparams({'seed': cli.config['seed_everything']}) 
    cli.trainer.fit(cli.model, cli.datamodule) 
    cli.trainer.test(cli.model, cli.datamodule, ckpt_path='best') 
    """
    流程如下：
    数据加载：通过 cli.datamodule.train_dataloader() 和 cli.datamodule.val_dataloader()。
    前向传播：调用 cli.model.forward()。
    反向传播和优化：基于损失函数自动计算梯度并更新参数。
    日志记录：通过训练器的 logger 记录训练指标。
    """