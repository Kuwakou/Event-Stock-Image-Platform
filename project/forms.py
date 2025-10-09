from flask_wtf import FlaskForm
from wtforms.fields import SubmitField, StringField, PasswordField, BooleanField
from wtforms.validators import InputRequired


class CheckoutForm(FlaskForm):
    """Form for user checkout."""
    #Personal Info
    name = StringField("Your full name", validators = [InputRequired()])
    #surname = StringField("Your surname", validators = [InputRequired()])
    mobile = StringField("Your mobile number", validators = [InputRequired()])
    #email = StringField("Your email", validators = [InputRequired(), email()])
    address = StringField("Your address", validators = [InputRequired()])

    #Credit Card Info
    accountname = StringField("Your account name", validators = [InputRequired()])
    cardnumber = StringField("Your card number", validators = [InputRequired()])
    expiry = StringField("Your card number", validators = [InputRequired()])
    cvc = StringField("Your card number", validators = [InputRequired()])
    agreeterm = BooleanField("Agree terms and License" , validators = [InputRequired()])
    checkout = SubmitField("Complete payment")