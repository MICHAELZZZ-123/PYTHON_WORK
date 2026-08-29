import torch
from ntdataset import NTDataset
from ptmodel import NumberTeller
from tqdm import tqdm


BATCH_SIZE=32
TEST_BATCH_SIZE=256
EPOCHS=10
LR=0.001
WEIGHT_DECAY=1e-4
AUGMENTATION_WORKERS=4


def f_aug(current_epoch,max_epochs):
    a=current_epoch/max_epochs
    if a<=0.15:
        return 0
    elif a>=0.85:
        return 1
    else:
        return (a-0.15)/0.7


def build_dataloader(dataset):
    """Use direct memory access for clean data and workers for CPU augmentation."""
    workers=0 if dataset.augmentation_strength==0.0 else AUGMENTATION_WORKERS
    options={
        "dataset":dataset,
        "batch_size":BATCH_SIZE,
        "shuffle":True,
        "num_workers":workers,
    }
    if workers>0:
        # Keep two prepared batches queued per worker while the model trains.
        options["prefetch_factor"]=2
    return torch.utils.data.DataLoader(**options)


def build_test_dataloader(dataset):
    """Build an ordered test loader, parallelizing only when augmentation is active."""
    workers=0 if dataset.augmentation_strength==0.0 else AUGMENTATION_WORKERS
    options={
        "dataset":dataset,
        "batch_size":TEST_BATCH_SIZE,
        "shuffle":False,
        "num_workers":workers,
    }
    if workers>0:
        options["prefetch_factor"]=2
    return torch.utils.data.DataLoader(**options)


def evaluate(model,dataloader,loss_function,epoch,test_name):
    """Evaluate the current model on every test sample at its configured strength."""
    model.eval()
    loss_sum=0.0
    correct_predictions=0
    evaluated_samples=0
    progress=tqdm(
        dataloader,
        desc=(
            f"{test_name} test {epoch+1}/{EPOCHS} "
            f"(augmentation {dataloader.dataset.augmentation_strength:.0%})"
        ),
        unit="batch",
        bar_format=(
            "{l_bar}{bar}| {n_fmt}/{total_fmt} "
            "[{elapsed}, eta {remaining}, {rate_fmt}{postfix}]"
        ),
    )

    with torch.inference_mode():
        for X,Y in progress:
            logits=model(X)
            loss=loss_function(logits,Y)
            batch_size=Y.shape[0]
            evaluated_samples+=batch_size
            loss_sum+=loss.item()*batch_size
            correct_predictions+=(logits.argmax(dim=1)==Y).sum().item()
            average_loss=loss_sum/evaluated_samples
            accuracy=correct_predictions/evaluated_samples
            progress.set_postfix(
                avg=f"{average_loss:.4f}",
                accuracy=f"{accuracy:.2%}",
                refresh=False,
            )

    return loss_sum/evaluated_samples,correct_predictions/evaluated_samples


def main():
    # Runtime objects live inside main so DataLoader workers can safely import
    # this module without constructing another dataset or starting training.
    f_loss=torch.nn.CrossEntropyLoss()
    nt=NumberTeller()
    optimizer=torch.optim.Adam(nt.parameters(),lr=LR,weight_decay=WEIGHT_DECAY)
    ds=NTDataset()
    test_ds=NTDataset(split="test")

    for epoch in range(EPOCHS):
        nt.train()
        ds.augmentation_strength=f_aug(epoch,EPOCHS)
        dataloader=build_dataloader(ds)
        loss_sum=0.0
        loss_square_sum=0.0
        completed_batches=0
        progress=tqdm(
            dataloader,
            desc=f"epoch {epoch+1}/{EPOCHS} (augmentation {ds.augmentation_strength:.0%})",
            unit="batch",
            bar_format=(
                "{l_bar}{bar}| {n_fmt}/{total_fmt} "
                "[{elapsed}, eta {remaining}, {rate_fmt}{postfix}]"
            ),
        )

        for X,Y in progress:
            logits=nt(X)
            loss=f_loss(logits,Y)
            loss.backward()
            optimizer.step()
            optimizer.zero_grad()

            # Update running statistics without retaining every batch loss in memory.
            loss_value=loss.item()
            completed_batches+=1
            loss_sum+=loss_value
            loss_square_sum+=loss_value*loss_value
            average_loss=loss_sum/completed_batches
            variance=max(0.0,loss_square_sum/completed_batches-average_loss*average_loss)
            standard_deviation=variance**0.5
            progress.set_postfix(
                avg=f"{average_loss:.4f}",
                std=f"{standard_deviation:.4f}",
                refresh=False,
            )

        # Clean accuracy measures normal generalization on an unchanging test set.
        test_ds.augmentation_strength=0.0
        clean_test_dataloader=build_test_dataloader(test_ds)
        clean_test_loss,clean_test_accuracy=evaluate(
            nt,clean_test_dataloader,f_loss,epoch,"clean"
        )
        tqdm.write(
            f"epoch {epoch+1}/{EPOCHS} clean test: "
            f"loss={clean_test_loss:.4f}, accuracy={clean_test_accuracy:.2%}"
        )

        # A fixed 100%-strength test measures robustness independently of the
        # progressive strength currently used for training.
        test_ds.augmentation_strength=1.0
        augmented_test_dataloader=build_test_dataloader(test_ds)
        augmented_test_loss,augmented_test_accuracy=evaluate(
            nt,augmented_test_dataloader,f_loss,epoch,"augmented"
        )
        tqdm.write(
            f"epoch {epoch+1}/{EPOCHS} augmented test (100%): "
            f"loss={augmented_test_loss:.4f}, "
            f"accuracy={augmented_test_accuracy:.2%}"
        )


if __name__=="__main__":
    main()
